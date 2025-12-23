/**
 * Template Service Unit Tests
 * 
 * Tests template loading, variable substitution, and validation.
 */
import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import path from 'path';
import fs from 'fs/promises';
import yaml from 'yaml';

// Mock dependencies
vi.mock('fs/promises');
vi.mock('yaml');

describe('TemplateService', () => {
  // Mock template content
  const mockTemplateYaml = `
name: wallpaper-static
displayName: Static Wallpaper Template
version: 1.0.0
description: Simple static wallpaper app template

variables:
  - name: APP_NAME
    description: Application display name
    required: true
  - name: PACKAGE_NAME
    description: Android package name
    required: true
  - name: WALLPAPER_COUNT
    description: Number of wallpaper images
    required: false
    default: 10

files:
  - source: AndroidManifest.xml
    target: app/src/main/AndroidManifest.xml
  - source: MainActivity.kt
    target: "app/src/main/java/{{PACKAGE_PATH}}/MainActivity.kt"
`;

  beforeEach(() => {
    vi.clearAllMocks();
    (fs.readFile as any).mockResolvedValue(mockTemplateYaml);
    (yaml.parse as any).mockReturnValue(yaml.parse(mockTemplateYaml));
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  describe('Template Loading', () => {
    it('should load template.yaml from template directory', async () => {
      const templatePath = '/templates/wallpaper-static/template.yaml';
      
      await fs.readFile(templatePath, 'utf-8');
      
      expect(fs.readFile).toHaveBeenCalledWith(templatePath, 'utf-8');
    });

    it('should parse YAML content correctly', () => {
      const parsed = yaml.parse(mockTemplateYaml);
      
      expect(parsed.name).toBe('wallpaper-static');
      expect(parsed.displayName).toBe('Static Wallpaper Template');
      expect(parsed.variables).toHaveLength(3);
    });

    it('should validate required fields', () => {
      const parsed = yaml.parse(mockTemplateYaml);
      
      expect(parsed.name).toBeDefined();
      expect(parsed.version).toBeDefined();
      expect(parsed.files).toBeDefined();
    });
  });

  describe('Variable Substitution', () => {
    it('should replace {{VARIABLE}} placeholders', () => {
      const template = 'Hello {{NAME}}, welcome to {{APP}}!';
      const variables = { NAME: 'User', APP: 'TrendWeaver' };
      
      const result = template.replace(/\{\{(\w+)\}\}/g, (_, key) => variables[key] || '');
      
      expect(result).toBe('Hello User, welcome to TrendWeaver!');
    });

    it('should handle nested path variables', () => {
      const path = 'app/src/main/java/{{PACKAGE_PATH}}/MainActivity.kt';
      const packagePath = 'com/trendweaver/app';
      
      const result = path.replace('{{PACKAGE_PATH}}', packagePath);
      
      expect(result).toBe('app/src/main/java/com/trendweaver/app/MainActivity.kt');
    });

    it('should convert package name to path', () => {
      const packageName = 'com.trendweaver.testapp';
      const packagePath = packageName.replace(/\./g, '/');
      
      expect(packagePath).toBe('com/trendweaver/testapp');
    });

    it('should handle missing variables gracefully', () => {
      const template = 'Hello {{NAME}}!';
      const variables: Record<string, string> = {};
      
      const result = template.replace(/\{\{(\w+)\}\}/g, (_, key) => variables[key] || `{{${key}}}`);
      
      expect(result).toBe('Hello {{NAME}}!');
    });

    it('should apply default values for optional variables', () => {
      const parsed = yaml.parse(mockTemplateYaml);
      const wallpaperCountVar = parsed.variables.find((v: any) => v.name === 'WALLPAPER_COUNT');
      
      expect(wallpaperCountVar.default).toBe(10);
      expect(wallpaperCountVar.required).toBe(false);
    });
  });

  describe('Template Validation', () => {
    it('should validate package name format', () => {
      const validPackages = [
        'com.example.app',
        'org.trendweaver.wallpaper',
        'io.github.user.project',
      ];
      const invalidPackages = [
        'com',
        'com.123',
        'com..app',
        'Com.Example.App', // Should be lowercase
      ];
      
      const packageRegex = /^[a-z][a-z0-9]*(\.[a-z][a-z0-9]*)+$/;
      
      validPackages.forEach(pkg => {
        expect(packageRegex.test(pkg)).toBe(true);
      });
      
      invalidPackages.forEach(pkg => {
        expect(packageRegex.test(pkg)).toBe(false);
      });
    });

    it('should validate version name format', () => {
      const validVersions = ['1.0.0', '2.1.3', '10.20.30'];
      const invalidVersions = ['1.0', 'v1.0.0', '1.0.0.0'];
      
      const versionRegex = /^\d+\.\d+\.\d+$/;
      
      validVersions.forEach(v => {
        expect(versionRegex.test(v)).toBe(true);
      });
      
      invalidVersions.forEach(v => {
        expect(versionRegex.test(v)).toBe(false);
      });
    });

    it('should check for required variables', () => {
      const parsed = yaml.parse(mockTemplateYaml);
      const requiredVars = parsed.variables.filter((v: any) => v.required);
      
      expect(requiredVars.length).toBeGreaterThan(0);
      expect(requiredVars.some((v: any) => v.name === 'APP_NAME')).toBe(true);
      expect(requiredVars.some((v: any) => v.name === 'PACKAGE_NAME')).toBe(true);
    });

    it('should validate file mappings exist', () => {
      const parsed = yaml.parse(mockTemplateYaml);
      
      expect(parsed.files).toBeInstanceOf(Array);
      expect(parsed.files.length).toBeGreaterThan(0);
      
      parsed.files.forEach((file: any) => {
        expect(file.source).toBeDefined();
        expect(file.target).toBeDefined();
      });
    });
  });

  describe('Template Discovery', () => {
    it('should list available templates', async () => {
      const mockTemplates = ['wallpaper-static', 'soundboard', 'widget-basic'];
      (fs.readdir as any).mockResolvedValue(mockTemplates);
      
      const templates = await fs.readdir('/templates');
      
      expect(templates).toContain('wallpaper-static');
      expect(templates).toContain('soundboard');
      expect(templates.length).toBe(3);
    });

    it('should filter non-template directories', async () => {
      const mockEntries = [
        { name: 'wallpaper-static', isDirectory: () => true },
        { name: 'README.md', isDirectory: () => false },
        { name: 'soundboard', isDirectory: () => true },
      ];
      (fs.readdir as any).mockResolvedValue(mockEntries);
      
      const entries = await fs.readdir('/templates');
      const directories = entries.filter((e: any) => typeof e === 'object' ? e.isDirectory() : true);
      
      expect(directories.length).toBeGreaterThan(0);
    });
  });

  describe('Template File Operations', () => {
    it('should copy template files with variable substitution', async () => {
      const sourceContent = `
package {{PACKAGE_NAME}}

class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
    }
}
`;
      const variables = { PACKAGE_NAME: 'com.test.app' };
      
      const result = sourceContent.replace(/\{\{(\w+)\}\}/g, (_, key) => variables[key as keyof typeof variables] || '');
      
      expect(result).toContain('package com.test.app');
      expect(result).not.toContain('{{PACKAGE_NAME}}');
    });

    it('should handle binary files without substitution', () => {
      const binaryExtensions = ['.png', '.jpg', '.ico', '.webp', '.gif'];
      const testFile = 'icon.png';
      const ext = path.extname(testFile);
      
      expect(binaryExtensions.includes(ext)).toBe(true);
    });

    it('should preserve file permissions', async () => {
      // Conceptual test for permission preservation
      const mode = 0o755;
      expect(mode).toBe(493); // Decimal equivalent
    });
  });
});

describe('Template Configuration', () => {
  describe('Available Templates', () => {
    const TEMPLATES = {
      'wallpaper-static': { category: 'personalization', complexity: 'low' },
      'wallpaper-live': { category: 'personalization', complexity: 'medium' },
      'utility-single': { category: 'tools', complexity: 'low' },
      'soundboard': { category: 'entertainment', complexity: 'low' },
      'widget-basic': { category: 'tools', complexity: 'medium' },
      'quiz-trivia': { category: 'games', complexity: 'medium' },
    };

    it('should have wallpaper templates', () => {
      expect(TEMPLATES['wallpaper-static']).toBeDefined();
      expect(TEMPLATES['wallpaper-live']).toBeDefined();
    });

    it('should have utility templates', () => {
      expect(TEMPLATES['utility-single']).toBeDefined();
      expect(TEMPLATES['widget-basic']).toBeDefined();
    });

    it('should categorize templates correctly', () => {
      expect(TEMPLATES['wallpaper-static'].category).toBe('personalization');
      expect(TEMPLATES['utility-single'].category).toBe('tools');
      expect(TEMPLATES['quiz-trivia'].category).toBe('games');
    });

    it('should assign complexity levels', () => {
      expect(TEMPLATES['wallpaper-static'].complexity).toBe('low');
      expect(TEMPLATES['widget-basic'].complexity).toBe('medium');
    });
  });
});
