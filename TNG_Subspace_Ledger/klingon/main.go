// The Klingon faction service on the shared eight-route contract.
package main

import (
	"cmp"
	"context"
	"log"
	"net"
	"net/http"
	"os"
	"strings"
	"time"
	"uuid"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgtype"
	"github.com/jackc/pgx/v5/pgxpool"
)

const (
	port = "8084"
	// A connect to a stopped Postgres container can hang instead of being refused.
	connectTimeout = 2 * time.Second
)

type server struct {
	pool *pgxpool.Pool
}

func main() {
	var missing []string
	for _, name := range []string{"DATABASE_URL", "GEMINI_API_KEY"} {
		if os.Getenv(name) == "" {
			missing = append(missing, name)
		}
	}
	if len(missing) > 0 {
		log.Fatalf("environment variables not set: %s", strings.Join(missing, ", "))
	}
	pool, err := openPool(os.Getenv("DATABASE_URL"))
	if err != nil {
		// The driver's message can repeat parts of the URL, which holds the password.
		log.Fatal("DATABASE_URL is not a postgresql://user:password@host:port/database URL")
	}
	service := &server{pool: pool}
	// Only containers set LISTEN_HOST; run on the host, the service stays on loopback.
	address := net.JoinHostPort(cmp.Or(os.Getenv("LISTEN_HOST"), "127.0.0.1"), port)
	log.Fatal(http.ListenAndServe(address, withCORS(withTraceID(service.routes()))))
}

func openPool(databaseURL string) (*pgxpool.Pool, error) {
	config, err := pgxpool.ParseConfig(databaseURL)
	if err != nil {
		return nil, err
	}
	config.MinConns, config.MaxConns = 5, 10
	config.ConnConfig.ConnectTimeout = connectTimeout
	config.AfterConnect = readTimestampsAsUTC
	return pgxpool.NewWithConfig(context.Background(), config)
}

// readTimestampsAsUTC overrides the driver's default of returning timestamps in the host's time zone.
func readTimestampsAsUTC(_ context.Context, connection *pgx.Conn) error {
	connection.TypeMap().RegisterType(&pgtype.Type{
		Name:  "timestamptz",
		OID:   pgtype.TimestamptzOID,
		Codec: &pgtype.TimestamptzCodec{ScanLocation: time.UTC},
	})
	return nil
}

func (s *server) routes() http.Handler {
	mux := http.NewServeMux()
	mux.Handle("GET /health", handle(s.checkHealth))
	mux.Handle("GET /logs", handle(s.listLogs))
	mux.Handle("GET /logs/{id}", handle(s.readLog))
	mux.Handle("POST /logs", handle(s.postLog))
	mux.Handle("PATCH /logs/{id}", handle(s.patchLog))
	mux.Handle("DELETE /logs/{id}", handle(s.removeLog))
	mux.Handle("POST /simulate/create", handle(s.simulateCreate))
	mux.Handle("POST /simulate/escalate/{id}", handle(s.simulateEscalation))
	return mux
}

func withTraceID(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.Header.Get("X-Trace-Id") == "" {
			r.Header.Set("X-Trace-Id", uuid.New().String())
		}
		w.Header().Set("X-Trace-Id", r.Header.Get("X-Trace-Id"))
		next.ServeHTTP(w, r)
	})
}

func withCORS(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Access-Control-Allow-Origin", "*")
		w.Header().Set("Access-Control-Expose-Headers", "X-Trace-Id")
		if r.Method == http.MethodOptions && r.Header.Get("Access-Control-Request-Method") != "" {
			w.Header().Set("Access-Control-Allow-Methods", "GET, POST, PATCH, DELETE")
			w.Header().Set("Access-Control-Allow-Headers", r.Header.Get("Access-Control-Request-Headers"))
			w.WriteHeader(http.StatusNoContent)
			return
		}
		next.ServeHTTP(w, r)
	})
}

// headerText reads a header as Latin-1: its bytes need not be UTF-8, which JSON and Postgres require.
func headerText(r *http.Request, name string) string {
	raw := r.Header.Get(name)
	runes := make([]rune, len(raw))
	for index := range len(raw) {
		runes[index] = rune(raw[index])
	}
	return string(runes)
}
