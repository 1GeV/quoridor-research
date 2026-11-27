import {
  closeSync, mkdirSync, openSync, readFileSync, rmdirSync, unlinkSync, writeSync,
} from 'node:fs';
import {join} from 'node:path';

const partitions = 128;
const bytesPerRow = 8;
const bufferSize = 64 * 1024;

export function finalPartition(wallIds) {
  let packed = 0;
  for (const wall of wallIds) packed = (packed << 7) | wall;
  return Math.imul(packed, 2654435761) >>> 25;
}

export function makeFinalSpool(directory) {
  mkdirSync(directory);
  const path = lane => join(directory, lane + '.bin');
  const sinks = new Map();
  function flush(sink) {
    if (sink.size) writeSync(sink.fd, sink.buffer, 0, sink.size);
    sink.size = 0;
  }
  function push(lane, layout, state) {
    let sink = sinks.get(lane);
    if (!sink) {
      sink = {fd: openSync(path(lane), 'wx'), buffer: Buffer.allocUnsafe(bufferSize), size: 0};
      sinks.set(lane, sink);
    }
    sink.buffer.writeUInt32LE(layout, sink.size);
    sink.buffer.writeUInt32LE(state, sink.size + 4);
    sink.size += bytesPerRow;
    if (sink.size === bufferSize) flush(sink);
  }
  function* consume() {
    for (const sink of sinks.values()) {
      flush(sink);
      closeSync(sink.fd);
    }
    for (let lane = 0; lane < partitions; lane++) {
      if (!sinks.has(lane)) continue;
      const rows = readFileSync(path(lane));
      yield {lane, rows};
      unlinkSync(path(lane));
    }
    rmdirSync(directory);
  }
  return {push, consume};
}
