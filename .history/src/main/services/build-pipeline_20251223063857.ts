/**
 * TrendWeaver Build Pipeline Service
 * Manages Android app build process using Gradle
 * 
 * @architecture Build orchestration with template-based generation
 * @tooling Gradle 8.4, Android SDK 34, Kotlin 1.9
 */

import { spawn, ChildProcess } from 'child_process';
import path from 'path';
import fs from 'fs/promises';
import { EventEmitter } from 'events';
import { getDatabase, apps, App, APP_TEMPLATES } from '../database';
import { eq } from 'drizzle-orm';

interface BuildConfig {
  appId: string;
  packageName: string;
  displayName: string;
  template: string;
  versionCode: number;
  versionName: string;
  spec: Record<string, unknown>;
}

interface BuildResult {
  success: boolean;
  apkPath?: string;
  aabPath?: string;
  error?: string;
  duration: number;
}

/**
 * Service class for managing the Android build pipeline
 */
export class BuildPipelineService extends EventEmitter {
  private buildQueue: string[] = [];
  private isBuilding = false;
  private gradleProcess: ChildProcess | null = null;
  
  private readonly TEMPLATES_DIR: string;
  private readonly BUILDS_DIR: string;
  private readonly ANDROID_SDK_ROOT: string;

  constructor() {
    super();
    this.TEMPLATES_DIR = path.join(__dirname, '../../templates');
    this.BUILDS_DIR = path.join(__dirname, '../../../builds');
    this.ANDROID_SDK_ROOT = process.env.ANDROID_SDK_ROOT || '';
  }

  /**
   * Initializes the build pipeline
   */
  async initialize(): Promise<void> {
    // Verify Android SDK
    if (!this.ANDROID_SDK_ROOT) {
      console.warn('[BuildPipeline] ANDROID_SDK_ROOT not set. Build functionality limited.');
    }

    // Ensure builds directory exists
    await fs.mkdir(this.BUILDS_DIR, { recursive: true });

    // Verify templates exist
    const templates = Object.values(APP_TEMPLATES);
    for (const template of templates) {
      const templatePath = path.join(this.TEMPLATES_DIR, template);
      try {
        await fs.access(templatePath);
        console.log(`[BuildPipeline] Template verified: ${template}`);
      } catch {
        console.warn(`[BuildPipeline] Template missing: ${template}`);
      }
    }

    console.log('[BuildPipeline] Initialized');
  }

  /**
   * Queues an app for building
   */
  async buildApp(appId: string): Promise<BuildResult> {
    const db = getDatabase();
    
    // Get app from database
    const app = await db.select().from(apps).where(eq(apps.id, appId)).get();
    if (!app) {
      throw new Error(`App not found: ${appId}`);
    }

    // Update build status
    await db.update(apps)
      .set({ buildStatus: 'building', buildStartedAt: new Date() })
      .where(eq(apps.id, appId));

    const startTime = Date.now();

    try {
      const result = await this.executeBuild({
        appId: app.id,
        packageName: app.packageName,
        displayName: app.displayName,
        template: app.template,
        versionCode: app.versionCode,
        versionName: app.versionName,
        spec: app.generatedSpec as Record<string, unknown> || {},
      });

      const duration = Date.now() - startTime;

      if (result.success) {
        await db.update(apps)
          .set({
            buildStatus: 'success',
            buildPath: result.aabPath || result.apkPath,
            buildCompletedAt: new Date(),
          })
          .where(eq(apps.id, appId));

        return { ...result, duration };
      } else {
        await db.update(apps)
          .set({
            buildStatus: 'failed',
            buildError: result.error,
            buildCompletedAt: new Date(),
          })
          .where(eq(apps.id, appId));

        return { ...result, duration };
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      const duration = Date.now() - startTime;

      await db.update(apps)
        .set({
          buildStatus: 'failed',
          buildError: errorMessage,
          buildCompletedAt: new Date(),
        })
        .where(eq(apps.id, appId));

      return { success: false, error: errorMessage, duration };
    }
  }

  /**
   * Executes the build process for an app
   */
  private async executeBuild(config: BuildConfig): Promise<BuildResult> {
    const buildDir = path.join(this.BUILDS_DIR, config.appId);
    
    // Step 1: Prepare build directory from template
    await this.prepareProjectFromTemplate(config, buildDir);

    // Step 2: Generate code from spec
    await this.generateCodeFromSpec(config, buildDir);

    // Step 3: Run Gradle build
    const gradleResult = await this.runGradleBuild(buildDir);

    if (!gradleResult.success) {
      return gradleResult;
    }

    // Step 4: Locate output artifacts
    const apkPath = path.join(buildDir, 'app/build/outputs/apk/release/app-release.apk');
    const aabPath = path.join(buildDir, 'app/build/outputs/bundle/release/app-release.aab');

    let outputApk: string | undefined;
    let outputAab: string | undefined;

    try {
      await fs.access(aabPath);
      outputAab = aabPath;
    } catch {
      // AAB not found
    }

    try {
      await fs.access(apkPath);
      outputApk = apkPath;
    } catch {
      // APK not found
    }

    return {
      success: true,
      apkPath: outputApk,
      aabPath: outputAab,
      duration: 0, // Will be set by caller
    };
  }

  /**
   * Prepares project directory from template
   */
  private async prepareProjectFromTemplate(config: BuildConfig, buildDir: string): Promise<void> {
    const templateDir = path.join(this.TEMPLATES_DIR, config.template);

    // Clean and recreate build directory
    await fs.rm(buildDir, { recursive: true, force: true });
    await fs.mkdir(buildDir, { recursive: true });

    // Copy template files
    await this.copyDirectory(templateDir, buildDir);

    // Update package name in build.gradle.kts
    const buildGradlePath = path.join(buildDir, 'app/build.gradle.kts');
    let buildGradle = await fs.readFile(buildGradlePath, 'utf-8');
    buildGradle = buildGradle
      .replace(/applicationId\s*=\s*"[^"]+"/g, `applicationId = "${config.packageName}"`)
      .replace(/versionCode\s*=\s*\d+/g, `versionCode = ${config.versionCode}`)
      .replace(/versionName\s*=\s*"[^"]+"/g, `versionName = "${config.versionName}"`);
    await fs.writeFile(buildGradlePath, buildGradle);

    // Update strings.xml with app name
    const stringsPath = path.join(buildDir, 'app/src/main/res/values/strings.xml');
    let strings = await fs.readFile(stringsPath, 'utf-8');
    strings = strings.replace(
      /<string name="app_name">[^<]+<\/string>/,
      `<string name="app_name">${this.escapeXml(config.displayName)}</string>`
    );
    await fs.writeFile(stringsPath, strings);

    console.log(`[BuildPipeline] Project prepared: ${config.packageName}`);
  }

  /**
   * Generates code from the AI-generated spec
   */
  private async generateCodeFromSpec(config: BuildConfig, buildDir: string): Promise<void> {
    // This is where template-specific code generation happens
    // Based on the template type, different code generation strategies are used
    
    switch (config.template) {
      case APP_TEMPLATES.WALLPAPER_STATIC:
        await this.generateStaticWallpaperCode(config, buildDir);
        break;
      case APP_TEMPLATES.WALLPAPER_LIVE:
        await this.generateLiveWallpaperCode(config, buildDir);
        break;
      case APP_TEMPLATES.UTILITY_SINGLE:
        await this.generateUtilityCode(config, buildDir);
        break;
      case APP_TEMPLATES.WATCHFACE_WEAROS:
        await this.generateWatchfaceCode(config, buildDir);
        break;
      case APP_TEMPLATES.SOUNDBOARD:
        await this.generateSoundboardCode(config, buildDir);
        break;
      default:
        console.warn(`[BuildPipeline] Unknown template: ${config.template}`);
    }

    console.log(`[BuildPipeline] Code generated for: ${config.packageName}`);
  }

  /**
   * Runs the Gradle build process
   */
  private async runGradleBuild(buildDir: string): Promise<BuildResult> {
    return new Promise((resolve) => {
      const gradleWrapper = process.platform === 'win32' ? 'gradlew.bat' : './gradlew';
      
      this.gradleProcess = spawn(gradleWrapper, ['assembleRelease', 'bundleRelease'], {
        cwd: buildDir,
        stdio: ['ignore', 'pipe', 'pipe'],
        env: {
          ...process.env,
          ANDROID_SDK_ROOT: this.ANDROID_SDK_ROOT,
          JAVA_HOME: process.env.JAVA_HOME,
        },
        shell: true,
      });

      let output = '';
      let errorOutput = '';

      this.gradleProcess.stdout?.on('data', (data: Buffer) => {
        output += data.toString();
        this.emit('build-output', data.toString());
      });

      this.gradleProcess.stderr?.on('data', (data: Buffer) => {
        errorOutput += data.toString();
        this.emit('build-error', data.toString());
      });

      this.gradleProcess.on('exit', (code) => {
        if (code === 0) {
          resolve({ success: true, duration: 0 });
        } else {
          resolve({
            success: false,
            error: errorOutput || `Gradle build failed with exit code ${code}`,
            duration: 0,
          });
        }
        this.gradleProcess = null;
      });

      this.gradleProcess.on('error', (error) => {
        resolve({
          success: false,
          error: `Gradle process error: ${error.message}`,
          duration: 0,
        });
        this.gradleProcess = null;
      });
    });
  }

  // Template-specific code generators (stubs - to be implemented)
  private async generateStaticWallpaperCode(config: BuildConfig, buildDir: string): Promise<void> {
    // TODO: Implement static wallpaper code generation
  }

  private async generateLiveWallpaperCode(config: BuildConfig, buildDir: string): Promise<void> {
    // TODO: Implement live wallpaper code generation
  }

  private async generateUtilityCode(config: BuildConfig, buildDir: string): Promise<void> {
    // TODO: Implement utility app code generation
  }

  private async generateWatchfaceCode(config: BuildConfig, buildDir: string): Promise<void> {
    // TODO: Implement WearOS watchface code generation
  }

  private async generateSoundboardCode(config: BuildConfig, buildDir: string): Promise<void> {
    // TODO: Implement soundboard code generation
  }

  // Utility methods
  private async copyDirectory(src: string, dest: string): Promise<void> {
    await fs.mkdir(dest, { recursive: true });
    const entries = await fs.readdir(src, { withFileTypes: true });

    for (const entry of entries) {
      const srcPath = path.join(src, entry.name);
      const destPath = path.join(dest, entry.name);

      if (entry.isDirectory()) {
        await this.copyDirectory(srcPath, destPath);
      } else {
        await fs.copyFile(srcPath, destPath);
      }
    }
  }

  private escapeXml(str: string): string {
    return str
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&apos;');
  }

  /**
   * Cancels the current build
   */
  cancelBuild(): void {
    if (this.gradleProcess) {
      this.gradleProcess.kill('SIGTERM');
      this.gradleProcess = null;
    }
  }

  /**
   * Shuts down the build pipeline
   */
  async shutdown(): Promise<void> {
    this.cancelBuild();
    console.log('[BuildPipeline] Shutdown complete');
  }
}
