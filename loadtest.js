import http from 'k6/http';
import { check } from 'k6';

export const options = {
    vus: 50,
    duration: '30s',
};

export default function () {
    const response = http.get(
        'http://localhost:8080/' + __ENV.CODE,
        { redirects: 0 }
    );

    check(response, {
        'status is 302': (r) => r.status === 302,
    });
}