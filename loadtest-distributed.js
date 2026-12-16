import http from 'k6/http';
import { check } from 'k6';

export const options = {
    vus: 50,
    duration: '30s',
    thresholds: {
        checks: ['rate==1'],
        http_req_failed: ['rate==0'],
    },
};

const codes = ['1', '2', '3', '4', '5', '6'];

export default function () {

    const index = Math.floor(
        Math.random() * codes.length
    );

    const code = codes[index];

    const response = http.get(
        `http://localhost:8080/${code}`,
        { redirects: 0 }
    );

    check(response, {
        'status is 302': (r) => r.status === 302,
    });
}