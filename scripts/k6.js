import http from "k6/http";
import { check, sleep } from "k6";

export const options = {
  stages: [
    { duration: "10s", target: 10 },
    { duration: "20s", target: 30 },
    { duration: "10s", target: 0 },
  ],
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<500"],
  },
};

const BASE = __ENV.BASE || "https://20-24-207-66.sslip.io";

export default function () {
  const res = http.get(`${BASE}/health`, { tags: { name: "health" } });
  check(res, { "health status is 200": (r) => r.status === 200 });

  if (__ITER % 5 === 0) {
    const home = http.get(`${BASE}/`, { tags: { name: "home" }, redirects: 0 });
    check(home, { "home status is 200/302/307": (r) => [200, 302, 307].includes(r.status) });
  }
  if (__ITER % 10 === 0) {
    const st = http.get(`${BASE}/api/v1/status`, { tags: { name: "status" } });
    check(st, { "status is 200": (r) => r.status === 200 });
  }
  sleep(1);
}
