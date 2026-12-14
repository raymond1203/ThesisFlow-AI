// 화면 시험의 연결 감시 (설계 10.8, T-09b M2). R-13 실험에서 쓴 모듈 그대로.
// Node의 모든 TCP 연결(net·tls·fetch)이 거치는 net.Socket.prototype.connect를 감싸
// localhost 밖이면 막고 기록한다. NODE_OPTIONS=--import 로 싣는다.
import fs from "node:fs";
import net from "node:net";

const LOG = process.env.NET_GUARD_LOG;
const LOCAL = new Set(["127.0.0.1", "::1", "localhost", "::ffff:127.0.0.1"]);
const original = net.Socket.prototype.connect;

net.Socket.prototype.connect = function guardedConnect(...args) {
  let first = args[0];
  if (Array.isArray(first)) first = first[0];
  let host;
  let port;
  if (first && typeof first === "object") {
    if (first.path) return original.apply(this, args);
    host = first.host;
    port = first.port;
  } else {
    port = first;
    host = typeof args[1] === "string" ? args[1] : undefined;
  }
  host = host ?? "localhost";
  if (!LOCAL.has(host)) {
    if (LOG) fs.appendFileSync(LOG, JSON.stringify({ host, port, pid: process.pid }) + "\n");
    const err = new Error(`net-guard: blocked ${host}:${port}`);
    process.nextTick(() => this.destroy(err));
    return this;
  }
  return original.apply(this, args);
};
