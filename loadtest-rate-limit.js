import http from 'k6/http';
import { check } from 'k6';
import { Counter } from 'k6/metrics';

const allowed = new Counter('allowed_requests');
const rejected = new Counter('rejected_requests');

http.setResponseCallback(http.expectedStatuses(302, 429));

export const options = {
    scenarios: {
        rate_limit_test: {
            executor: 'shared-iterations',
            vus: 50,
            iterations: 1000,
            maxDuration: '30s',
        },
    },
    thresholds: {
        checks: ['rate==1'],
        http_req_failed: ['rate==0'],
    },
};

export default function () {
    const res = http.get(
        'http://localhost:8080/1',
        { redirects: 0 }
    );

    if (res.status === 302) {
        allowed.add(1);
    }

    if (res.status === 429) {
        rejected.add(1);
    }

    check(res, {
        'valid response': (r) =>
            r.status === 302 || r.status === 429,
    });
}