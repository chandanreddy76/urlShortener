import http from 'k6/http';
import { check } from 'k6';
import { Counter } from 'k6/metrics';
import exec from 'k6/execution';

const successfulWrites = new Counter('successful_writes');
const failedWrites = new Counter('failed_writes');

export const options = {
    scenarios: {
        concurrent_writes: {
            executor: 'shared-iterations',
            vus: 20,
            iterations: 1000,
            maxDuration: '2m',
        },
    },
    thresholds: {
        checks: ['rate==1'],
        http_req_failed: ['rate==0'],
    },
};

export default function () {

    const payload = JSON.stringify({
        url: `https://example.com/shard-test-203/${exec.scenario.iterationInTest}`
    });

    const params = {
        headers: {
            'Content-Type': 'application/json',
        },
    };

    const response = http.post(
        'http://localhost:8080/shorten',
        payload,
        params
    );

    let shortUrl = '';

    try {
        shortUrl = response.json('shortUrl');
    } catch (e) {
        shortUrl = '';
    }

    const success = check(response, {
        'status is 200': (r) => r.status === 200,
        'short URL generated': () =>
            typeof shortUrl === 'string' &&
            shortUrl.startsWith('http://localhost:8080/'),
    });

    if (success) {
        successfulWrites.add(1);
    } else {
        failedWrites.add(1);
    }
}