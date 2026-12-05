package cardassian;

import org.springframework.http.HttpStatus;

/** A failure that is returned to the caller as RFC 9457 problem details. */
class Problem extends RuntimeException {

    final HttpStatus status;

    Problem(HttpStatus status, String detail) {
        super(detail);
        this.status = status;
    }
}
