package main

import (
    "context"
    "crypto/hmac"
    "crypto/sha256"
    "encoding/base64"
    "encoding/json"
    "fmt"
    "net/http"
    "os"
    "strings"
    "time"

    "github.com/go-redis/redis/v8"
    "github.com/golang-jwt/jwt/v5"
)

type signedPostResponse struct {
    URL    string            `json:"url"`
    Fields map[string]string `json:"fields"`
}

type sessionPayload struct {
    CompanyID string `json:"company_id"`
    UserID    string `json:"user_id"`
    Exp       int64  `json:"exp"`
}

var redisClient *redis.Client

func main() {
    redisClient = redis.NewClient(&redis.Options{
        Addr:     getEnv("REDIS_URL", "localhost:6379"),
        Password: getEnv("REDIS_PASSWORD", ""),
        DB:       0,
    })

    mux := http.NewServeMux()
    mux.HandleFunc("/upload-coordinator", requireJWT(handleUploadCoordinator))
    mux.HandleFunc("/events", requireJWT(handleSSEEvents))

    port := getEnv("EDGE_PORT", "8080")
    http.ListenAndServe(":"+port, mux)
}

func getEnv(key string, fallback string) string {
    value := strings.TrimSpace(os.Getenv(key))
    if value == "" {
        return fallback
    }
    return value
}

func requireJWT(next http.HandlerFunc) http.HandlerFunc {
    return func(w http.ResponseWriter, r *http.Request) {
        tokenCookie, err := r.Cookie("veritas_session")
        if err != nil {
            http.Error(w, "Missing session token", http.StatusUnauthorized)
            return
        }

        claims, err := validateJWT(tokenCookie.Value)
        if err != nil {
            http.Error(w, "Invalid session token", http.StatusUnauthorized)
            return
        }

        ctx := context.WithValue(r.Context(), "session", claims)
        next(w, r.WithContext(ctx))
    }
}

func validateJWT(rawToken string) (*sessionPayload, error) {
    secret := []byte(getEnv("JWT_SIGNING_KEY", "supersecret"))
    token, err := jwt.ParseWithClaims(rawToken, &sessionPayload{}, func(token *jwt.Token) (interface{}, error) {
        if _, ok := token.Method.(*jwt.SigningMethodHMAC); !ok {
            return nil, fmt.Errorf("unexpected signing method")
        }
        return secret, nil
    })
    if err != nil {
        return nil, err
    }

    claims, ok := token.Claims.(*sessionPayload)
    if !ok || !token.Valid || claims.Exp < time.Now().Unix() {
        return nil, fmt.Errorf("invalid or expired token")
    }

    return claims, nil
}

func handleUploadCoordinator(w http.ResponseWriter, r *http.Request) {
    if r.Method != http.MethodPost {
        http.Error(w, "Method not allowed", http.StatusMethodNotAllowed)
        return
    }

    var payload struct {
        FileName  string `json:"file_name"`
        CompanyID string `json:"company_id"`
        ContentType string `json:"content_type"`
    }
    if err := json.NewDecoder(r.Body).Decode(&payload); err != nil {
        http.Error(w, "Invalid request body", http.StatusBadRequest)
        return
    }

    if payload.FileName == "" || payload.CompanyID == "" || payload.ContentType == "" {
        http.Error(w, "Missing upload metadata", http.StatusBadRequest)
        return
    }

    policy, err := generatePresignedPost(payload.CompanyID, payload.FileName, payload.ContentType)
    if err != nil {
        http.Error(w, "Failed to create upload policy", http.StatusInternalServerError)
        return
    }

    w.Header().Set("Content-Type", "application/json")
    json.NewEncoder(w).Encode(policy)
}

func generatePresignedPost(companyID, fileName, contentType string) (*signedPostResponse, error) {
    bucket := getEnv("CLOUDFLARE_R2_BUCKET", "veritas-uploads")
    region := getEnv("AWS_REGION", "us-east-1")
    accessKey := getEnv("AWS_ACCESS_KEY_ID", "")
    secretKey := getEnv("AWS_SECRET_ACCESS_KEY", "")

    if accessKey == "" || secretKey == "" {
        return nil, fmt.Errorf("missing storage credentials")
    }

    key := fmt.Sprintf("%s/%s/%s", companyID, time.Now().UTC().Format("20060102"), fileName)
    expiration := time.Now().UTC().Add(15 * time.Minute).Format(time.RFC3339)
    policyDocument := map[string]any{
        "expiration": expiration,
        "conditions": []any{
            map[string]string{"bucket": bucket},
            map[string]string{"key": key},
            map[string]string{"Content-Type": contentType},
            []string{"starts-with", "$x-company-id", companyID},
        },
    }

    policyBytes, err := json.Marshal(policyDocument)
    if err != nil {
        return nil, err
    }

    encodedPolicy := base64.StdEncoding.EncodeToString(policyBytes)
    h := hmac.New(sha256.New, []byte(secretKey))
    _, _ = h.Write([]byte(encodedPolicy))
    signature := base64.StdEncoding.EncodeToString(h.Sum(nil))

    url := fmt.Sprintf("https://%s.r2.cloudflarestorage.com", bucket)
    return &signedPostResponse{
        URL: url,
        Fields: map[string]string{
            "key":            key,
            "policy":         encodedPolicy,
            "x-amz-algorithm": "AWS4-HMAC-SHA256",
            "x-amz-credential": fmt.Sprintf("%s/%s/%s/s3/aws4_request", accessKey, time.Now().UTC().Format("20060102"), region),
            "x-amz-date":    time.Now().UTC().Format("20060102T150405Z"),
            "x-amz-signature": signature,
            "Content-Type":  contentType,
            "x-company-id":  companyID,
        },
    }, nil
}

func handleSSEEvents(w http.ResponseWriter, r *http.Request) {
    ctx := r.Context()
    session := ctx.Value("session").(*sessionPayload)
    channel := fmt.Sprintf("agent-status:%s", session.CompanyID)
    pubsub := redisClient.Subscribe(ctx, channel)
    defer pubsub.Close()

    w.Header().Set("Content-Type", "text/event-stream")
    w.Header().Set("Cache-Control", "no-cache")
    w.Header().Set("Connection", "keep-alive")

    flusher, ok := w.(http.Flusher)
    if !ok {
        http.Error(w, "Streaming unsupported", http.StatusInternalServerError)
        return
    }

    notify := w.(http.CloseNotifier).CloseNotify()
    messageChannel := pubsub.Channel()

    for {
        select {
        case <-notify:
            return
        case msg, ok := <-messageChannel:
            if !ok {
                return
            }
            fmt.Fprintf(w, "data: %s\n\n", strings.TrimSpace(msg.Payload))
            flusher.Flush()
        case <-ctx.Done():
            return
        }
    }
}
