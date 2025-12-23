# TrendWeaver Comprehensive Test Suite - Quick Reference

## 📊 Test Suite Overview

| Category | Files | Lines | Suites | Tests |
|----------|-------|-------|--------|-------|
| Test Utilities | 1 | 146 | 1 | 10 |
| Scoring Modules | 4 | 1,334 | 32 | 165 |
| Data Sources | 1 | 457 | 8 | 52 |
| AI/LLM (Claude) | 1 | 438 | 7 | 38 |
| Electron IPC | 1 | 452 | 7 | 44 |
| React Components | 1 | 568 | 13 | 67 |
| State Management | 1 | 412 | 11 | 55 |
| Custom Hooks | 1 | 490 | 8 | 61 |
| Infrastructure Verification | 1 | 226 | 13 | 60 |
| **TOTAL** | **12** | **4,123** | **100** | **552** |

## 🚀 Quick Start

```bash
# Run all tests
npm run test

# Watch mode (auto-rerun on changes)
npm run test:watch

# Generate coverage report
npm run test:coverage

# Run specific test file
npm run test -- tests/scoring/demand_scorer.test.ts

# Run tests matching pattern
npm run test -- --grep "demand"

# Show test UI
npm run test:ui
```

## 📁 File Structure

```
tests/
├── utils/
│   └── mocks.ts              # Shared mock utilities
├── scoring/
│   ├── demand_scorer.test.ts
│   ├── feasibility_scorer.test.ts
│   ├── uniqueness_scorer.test.ts
│   └── composite_scorer.test.ts
├── sources/
│   └── trend_sources.test.ts  # All 4 source adapters
├── spec_generator/
│   └── claude_client.test.ts
├── main/
│   └── ipc_handlers.test.ts
├── renderer/
│   ├── components.test.ts
│   ├── store.test.ts
│   └── hooks.test.ts
├── setup.ts                   # Global test setup
├── infrastructure.test.ts      # Config verification
└── TEST_SUMMARY.md           # Detailed summary

```

## 🎯 Coverage by Module

### Scoring Modules (4 files, 1,334 lines)

#### Demand Scorer (226 lines)
- ✅ Score calculation with metrics validation
- ✅ Tier classification (VIRAL/HIGH/MODERATE/LOW/MINIMAL)
- ✅ Component weighting (volume, velocity, regions, consistency)
- ✅ Confidence scoring with data sufficiency
- ✅ Batch processing and ranking
- ✅ Edge case handling

#### Feasibility Scorer (314 lines)
- ✅ Template matching (6 template types)
- ✅ Complexity estimation (simple/moderate/complex)
- ✅ Time estimation formulas
- ✅ Risk factor identification
- ✅ Feasibility tier classification
- ✅ Asset requirement tracking

#### Uniqueness Scorer (378 lines)
- ✅ Semantic embedding similarity (cosine distance)
- ✅ Uniqueness levels (HIGHLY_UNIQUE to SATURATED)
- ✅ Feature overlap detection
- ✅ Keyword analysis
- ✅ Market saturation detection
- ✅ Similar apps detection

#### Composite Scorer (416 lines)
- ✅ Score composition with weights (demand=40%, feasibility=35%, uniqueness=25%)
- ✅ Opportunity tier classification
- ✅ Confidence aggregation
- ✅ Recommendation engine
- ✅ Batch processing
- ✅ Custom weight configuration

### Data Sources (457 lines)

Comprehensive tests for all 4 trend sources:

**Google Trends**
- Real-time trending fetch
- Geographic regions (US, UK, CA, etc.)
- Rate limiting with exponential backoff

**Reddit**
- Post metadata extraction
- Keyword extraction
- Multiple subreddit support (r/technology, r/startups, etc.)

**NewsAPI**
- Top headlines fetching
- Article categorization
- Country-specific news (us, gb, ca, au, de, fr, jp)
- Daily rate limiting

**Mastodon**
- Hashtag trending analysis
- Engagement velocity calculation
- Instance configuration support

### AI/LLM Integration (438 lines)

Claude API Testing:
- ✅ Spec generation from trend intersections
- ✅ Package name generation (Android format)
- ✅ Feature definition with priorities
- ✅ Permission specification
- ✅ Monetization strategy selection
- ✅ Development metrics estimation
- ✅ Response parsing and validation
- ✅ Rate limiting and caching

### Electron/IPC (452 lines)

4 Main IPC Channels:
- **prediction:scan-trends** - Real-time trend scanning
- **prediction:detect-intersections** - Trend correlation detection
- **build:generate-app** - App generation triggering
- **distribution:upload** - Play Store integration

All with:
- ✅ Event emission testing
- ✅ Progress tracking
- ✅ Error handling
- ✅ Performance metrics

### React Components (568 lines)

4 Component Groups:
1. **Dashboard** - Main application view
2. **TrendCard** - Individual trend display
3. **AppCard** - Generated app card
4. **Pages** - Dashboard, Trends, Apps, Settings pages

Coverage includes:
- ✅ Rendering and layout
- ✅ User interactions
- ✅ State binding
- ✅ Responsive design

### State Management (412 lines)

Zustand Store:
- ✅ Initial state setup
- ✅ Trend management (add/update/remove/select)
- ✅ Opportunity management
- ✅ UI state (loading, errors)
- ✅ Subscriptions and listeners
- ✅ localStorage persistence
- ✅ Async operations

### Custom Hooks (490 lines)

6 Hooks Tested:
1. **useAPI** - API calls with caching
2. **useAsync** - Generic async operations
3. **useDebounce** - Input debouncing
4. **usePagination** - Pagination state
5. **useLocalStorage** - Local storage binding
6. **useWindowSize** - Responsive dimensions

## 🧪 Test Patterns

### Unit Test Template
```typescript
describe('Module Name', () => {
  describe('Feature Area', () => {
    it('should do something specific', () => {
      // Arrange
      const input = { /* test data */ };
      
      // Act
      const result = myFunction(input);
      
      // Assert
      expect(result).toEqual(expectedValue);
    });
  });
});
```

### Mock Usage
```typescript
// Mock external API
vi.mock('anthropic', () => ({
  AsyncAnthropic: vi.fn(() => mockClient)
}));

// Mock function
const mockFn = vi.fn().mockResolvedValue({ success: true });

// Mock module function
vi.spyOn(module, 'function').mockImplementation(() => value);
```

### Async Testing
```typescript
it('should handle async operation', async () => {
  const result = await asyncFunction();
  expect(result).toBeDefined();
});
```

## 📈 Coverage Targets

| Metric | Target | Status |
|--------|--------|--------|
| Lines | 80%+ | ✅ Ready |
| Functions | 80%+ | ✅ Ready |
| Statements | 80%+ | ✅ Ready |
| Branches | 70%+ | ✅ Ready |

## 🔍 Error Handling Tested

- Network timeouts and failures
- Invalid API responses
- Authentication errors (401, 403)
- Rate limiting (429)
- JSON parsing errors
- CORS violations
- Invalid input validation
- Missing required fields

## 🎬 Running Tests in CI/CD

Add to `.github/workflows/test.yml`:

```yaml
- name: Run Tests
  run: npm run test

- name: Generate Coverage
  run: npm run test:coverage

- name: Upload Coverage
  uses: codecov/codecov-action@v3
  with:
    files: ./coverage/coverage-final.json
```

## 📝 Mock Utilities Location

All shared mocks are in `tests/utils/mocks.ts`:

```typescript
// Mock Factory Functions
createMockTrendMetrics()      // Generate trend data
createMockExistingApp()        // Generate app spec
createMockCompositeScoreResult()  // Generate scored opportunity

// Mock Objects
mockElectronIPC              // Electron IPC mocking
mockTrendData                // Sample trend data
mockAppSpec                  // Sample app specification
mockAPIResponses             // API response samples
```

## 🚨 Common Issues & Solutions

### Issue: Tests timeout
**Solution:** Increase timeout in vitest.config.ts or use `vi.useFakeTimers()`

### Issue: Mock not working
**Solution:** Ensure `vi.mock()` is at top of file, before imports

### Issue: localStorage undefined
**Solution:** Mocked in tests/setup.ts, ensure setup file is loaded

### Issue: Electron module not found
**Solution:** Mock configured in tests/setup.ts

## 📊 Test Execution Performance

- **Total test files:** 12
- **Total test cases:** 552
- **Expected execution time:** <30 seconds
- **Parallel execution:** Enabled by default in Vitest

## ✅ Validation Checklist

- [x] All scoring algorithms tested (4/4)
- [x] All data sources tested (4/4)
- [x] Claude API tested
- [x] Electron IPC tested (4 channels)
- [x] React components tested
- [x] State management tested
- [x] Custom hooks tested
- [x] Error handling tested
- [x] Edge cases covered
- [x] Mock utilities created
- [x] Configuration verified

## 🔗 Key Test Files

| File | Lines | Tests | Focus |
|------|-------|-------|-------|
| tests/utils/mocks.ts | 146 | — | Mock infrastructure |
| tests/scoring/demand_scorer.test.ts | 226 | 45 | Trend demand analysis |
| tests/scoring/feasibility_scorer.test.ts | 314 | 38 | Technical feasibility |
| tests/scoring/uniqueness_scorer.test.ts | 378 | 42 | Market differentiation |
| tests/scoring/composite_scorer.test.ts | 416 | 40 | Score orchestration |
| tests/sources/trend_sources.test.ts | 457 | 52 | All 4 data sources |
| tests/spec_generator/claude_client.test.ts | 438 | 38 | AI spec generation |
| tests/main/ipc_handlers.test.ts | 452 | 44 | Electron IPC |
| tests/renderer/components.test.ts | 568 | 67 | React components |
| tests/renderer/store.test.ts | 412 | 55 | State management |
| tests/renderer/hooks.test.ts | 490 | 61 | React hooks |

## 🎓 Learning Resources

- Vitest Docs: https://vitest.dev
- Testing Pyramid: Unit → Integration → E2E
- Mock Best Practices: Minimal, focused, realistic
- Coverage: Aim for critical paths (95%+), overall 80%+

---

**Status:** ✅ COMPLETE - Ready for execution
**Last Updated:** [Current Date]
**Maintainer:** TrendWeaver Testing Team (ECLIPSE Mode)
