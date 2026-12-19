import http from 'k6/http';
import { check } from 'k6';

http.setResponseCallback(http.expectedStatuses(404));

export const options = {
    vus: 50,
    duration: '10s',
    thresholds: {
        checks: ['rate==1'],
        http_req_failed: ['rate==0'],
    },
};

export default function () {
    const res = http.get(
        'http://localhost:8080/doesnotexist',
        { redirects: 0 }
    );

    check(res, {
        'status is 404': (r) => r.status === 404,
    });
}