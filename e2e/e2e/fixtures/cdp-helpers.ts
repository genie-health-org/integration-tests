import { CDPSession } from '@playwright/test';

/**
 * WebSocket traffic monitor using Chrome DevTools Protocol.
 * Captures all WebSocket frames for consumer/provider communication debugging.
 *
 * @example
 * ```typescript
 * const cdp = await context.newCDPSession(page);
 * const monitor = new WebSocketMonitor(cdp);
 * await monitor.start();
 *
 * // ... run your test ...
 *
 * const frames = monitor.getFrames();
 * console.log('Captured WebSocket frames:', frames);
 * ```
 */
export class WebSocketMonitor {
  private frames: Array<{
    direction: 'sent' | 'received';
    requestId: string;
    opcode: number;
    data: string;
    timestamp: number;
  }> = [];

  private wsConnections: Map<string, { url: string; timestamp: number }> = new Map();

  constructor(private cdp: CDPSession) {}

  /**
   * Start monitoring WebSocket traffic.
   */
  async start(): Promise<void> {
    await this.cdp.send('Network.enable');

    // Track WebSocket connections
    this.cdp.on('Network.webSocketCreated', (event) => {
      this.wsConnections.set(event.requestId, {
        url: event.url,
        timestamp: Date.now(),
      });
    });

    this.cdp.on('Network.webSocketClosed', (event) => {
      this.wsConnections.delete(event.requestId);
    });

    // Track sent frames
    this.cdp.on('Network.webSocketFrameSent', (event) => {
      this.frames.push({
        direction: 'sent',
        requestId: event.requestId,
        opcode: event.response.opcode,
        data: event.response.payloadData,
        timestamp: Date.now(),
      });
    });

    // Track received frames
    this.cdp.on('Network.webSocketFrameReceived', (event) => {
      this.frames.push({
        direction: 'received',
        requestId: event.requestId,
        opcode: event.response.opcode,
        data: event.response.payloadData,
        timestamp: Date.now(),
      });
    });
  }

  /**
   * Get all captured WebSocket frames.
   */
  getFrames() {
    return [...this.frames];
  }

  /**
   * Get frames filtered by direction.
   */
  getSentFrames() {
    return this.frames.filter((f) => f.direction === 'sent');
  }

  getReceivedFrames() {
    return this.frames.filter((f) => f.direction === 'received');
  }

  /**
   * Get active WebSocket connections.
   */
  getActiveConnections() {
    return Array.from(this.wsConnections.entries()).map(([id, info]) => ({
      requestId: id,
      ...info,
    }));
  }

  /**
   * Clear captured frames.
   */
  clear(): void {
    this.frames = [];
  }

  /**
   * Parse JSON payloads from frames.
   */
  getParsedFrames<T = unknown>(): Array<{
    direction: 'sent' | 'received';
    data: T;
    timestamp: number;
  }> {
    return this.frames
      .filter((f) => f.opcode === 1) // Text frames only
      .map((f) => {
        try {
          return {
            direction: f.direction,
            data: JSON.parse(f.data) as T,
            timestamp: f.timestamp,
          };
        } catch {
          return null;
        }
      })
      .filter((f): f is NonNullable<typeof f> => f !== null);
  }
}

/**
 * Performance profiler using Chrome DevTools Protocol.
 * Captures CPU/memory metrics during multi-agent tests.
 *
 * @example
 * ```typescript
 * const profiler = new PerformanceProfiler(cdp);
 * await profiler.startTracing();
 *
 * // ... run your test ...
 *
 * const trace = await profiler.stopTracing();
 * const metrics = await profiler.getMetrics();
 * ```
 */
export class PerformanceProfiler {
  constructor(private cdp: CDPSession) {}

  /**
   * Start performance tracing.
   */
  async startTracing(
    categories = ['devtools.timeline', 'v8.execute', 'blink.user_timing']
  ): Promise<void> {
    await this.cdp.send('Tracing.start', {
      categories: categories.join(','),
      transferMode: 'ReturnAsStream',
    });
  }

  /**
   * Stop tracing and return the trace data.
   */
  async stopTracing(): Promise<string> {
    const { stream } = (await this.cdp.send('Tracing.end')) as { stream: string };
    let trace = '';
    let eof = false;

    while (!eof) {
      const result = (await this.cdp.send('IO.read', { handle: stream })) as {
        data: string;
        base64Encoded: boolean;
        eof: boolean;
      };
      trace += result.base64Encoded
        ? Buffer.from(result.data, 'base64').toString()
        : result.data;
      eof = result.eof;
    }

    return trace;
  }

  /**
   * Get current performance metrics.
   */
  async getMetrics(): Promise<Record<string, number>> {
    const { metrics } = (await this.cdp.send('Performance.getMetrics')) as {
      metrics: Array<{ name: string; value: number }>;
    };
    return Object.fromEntries(metrics.map((m) => [m.name, m.value]));
  }

  /**
   * Take a heap snapshot.
   */
  async takeHeapSnapshot(): Promise<string> {
    let heapSnapshot = '';

    this.cdp.on('HeapProfiler.addHeapSnapshotChunk', (params) => {
      heapSnapshot += params.chunk;
    });

    await this.cdp.send('HeapProfiler.enable');
    await this.cdp.send('HeapProfiler.takeHeapSnapshot', { reportProgress: false });

    return heapSnapshot;
  }
}

/**
 * Code coverage collector using Chrome DevTools Protocol.
 * Captures JS/CSS coverage during E2E tests.
 *
 * @example
 * ```typescript
 * const coverage = new CoverageCollector(cdp);
 * await coverage.startJSCoverage();
 *
 * // ... run your test ...
 *
 * const result = await coverage.stopJSCoverage();
 * ```
 */
export class CoverageCollector {
  constructor(private cdp: CDPSession) {}

  /**
   * Start collecting JavaScript coverage.
   */
  async startJSCoverage(): Promise<void> {
    await this.cdp.send('Profiler.enable');
    await this.cdp.send('Profiler.startPreciseCoverage', {
      callCount: true,
      detailed: true,
    });
  }

  /**
   * Stop collecting JavaScript coverage and return results.
   */
  async stopJSCoverage(): Promise<
    Array<{
      scriptId: string;
      url: string;
      functions: Array<{
        functionName: string;
        ranges: Array<{
          startOffset: number;
          endOffset: number;
          count: number;
        }>;
      }>;
    }>
  > {
    const { result } = (await this.cdp.send('Profiler.takePreciseCoverage')) as {
      result: Array<{
        scriptId: string;
        url: string;
        functions: Array<{
          functionName: string;
          ranges: Array<{
            startOffset: number;
            endOffset: number;
            count: number;
          }>;
        }>;
      }>;
    };
    await this.cdp.send('Profiler.stopPreciseCoverage');
    return result;
  }

  /**
   * Start collecting CSS coverage.
   */
  async startCSSCoverage(): Promise<void> {
    await this.cdp.send('CSS.enable');
    await this.cdp.send('CSS.startRuleUsageTracking');
  }

  /**
   * Stop collecting CSS coverage and return results.
   */
  async stopCSSCoverage(): Promise<
    Array<{
      styleSheetId: string;
      startOffset: number;
      endOffset: number;
      used: boolean;
    }>
  > {
    const { ruleUsage } = (await this.cdp.send('CSS.stopRuleUsageTracking')) as {
      ruleUsage: Array<{
        styleSheetId: string;
        startOffset: number;
        endOffset: number;
        used: boolean;
      }>;
    };
    return ruleUsage;
  }
}

/**
 * Network interceptor for testing specific network conditions.
 */
export class NetworkInterceptor {
  constructor(private cdp: CDPSession) {}

  /**
   * Simulate slow network conditions.
   */
  async setNetworkConditions(options: {
    offline?: boolean;
    downloadThroughput?: number;
    uploadThroughput?: number;
    latency?: number;
  }): Promise<void> {
    await this.cdp.send('Network.emulateNetworkConditions', {
      offline: options.offline ?? false,
      downloadThroughput: options.downloadThroughput ?? -1,
      uploadThroughput: options.uploadThroughput ?? -1,
      latency: options.latency ?? 0,
    });
  }

  /**
   * Simulate 3G network.
   */
  async simulate3G(): Promise<void> {
    await this.setNetworkConditions({
      downloadThroughput: (750 * 1024) / 8, // 750 kb/s
      uploadThroughput: (250 * 1024) / 8, // 250 kb/s
      latency: 100, // 100ms
    });
  }

  /**
   * Simulate offline mode.
   */
  async goOffline(): Promise<void> {
    await this.setNetworkConditions({ offline: true });
  }

  /**
   * Reset to normal network conditions.
   */
  async resetNetwork(): Promise<void> {
    await this.setNetworkConditions({});
  }
}
