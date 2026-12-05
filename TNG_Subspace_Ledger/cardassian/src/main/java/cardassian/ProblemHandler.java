package cardassian;

import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RequestAttribute;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
class ProblemHandler {

    private record ProblemDetails(String type, String title, int status, String detail, String traceId) {
    }

    @ExceptionHandler(Problem.class)
    ResponseEntity<ProblemDetails> report(Problem problem, @RequestAttribute(TraceFilter.TRACE_ID) String traceId) {
        var details = new ProblemDetails(
                "about:blank", problem.status.getReasonPhrase(), problem.status.value(), problem.getMessage(), traceId);
        return ResponseEntity.status(problem.status).contentType(MediaType.APPLICATION_PROBLEM_JSON).body(details);
    }
}
