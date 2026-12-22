# AIOdds Monitoring & Observability

## Health Endpoints

| Endpoint | Purpose | Platform |
|----------|---------|----------|
| GET /health | Basic liveness check | All |
| GET /health/db | Database connectivity | All |
| GET /health/redis | Redis connectivity | All |
| GET /health/full | All dependencies | All |
| GET /docs | API documentation | All |
| GET /metrics | Prometheus metrics | All |

### Health Check Commands

```bash
# Docker
curl http://localhost:8000/health/full

# Production
curl https://aiodds.up.railway.app/health/full
curl https://aiodds.fly.dev/health/full
curl https://aiodds.herokuapp.com/health/full
```

## Anomaly Detection System

### Thresholds

| Metric | Threshold | Unit | Description |
|--------|-----------|------|-------------|
| Probability Change | 3.0σ | Z-score | Live vs pre-match probability |
| Latency Anomaly | 2.0σ | Z-score | API response time deviation |

### Detection Logic

```
Anomaly = |current_value - baseline_mean| / baseline_std > threshold

Where:
- baseline_mean = Historical average for same condition
- baseline_std = Historical standard deviation
- threshold = Sport-specific threshold (default: 3.0σ)
```

### Anomaly Types

| Type | Trigger | Alert Class |
|------|---------|-------------|
| WICKET_SHOCK | Cricket wicket event | Post-wicket probability shift |
| SET_SHOCK | Volleyball set change | Post-set probability reset |
| GAME_SHOCK | Basketball stoppage | Major event odds impact |
| SHARP_MOVEMENT | Odds line change | Model-odds inconsistency |
| VALUE | +EV detected | Positive expected value |

## Prometheus Metrics

### Application Metrics
```
# HELP aiodds_prediction_total Total predictions made
# TYPE aiodds_prediction_total counter
aiodds_prediction_total{sport="basketball",status="success"} 1523

# HELP aiodds_alert_generated_total Alerts generated
# TYPE aiodds_alert_generated_total counter
aiodds_alert_generated_total{type="VALUE",sport="tennis"} 47

# HELP aiodds_api_latency_seconds API response latency
# TYPE aiodds_api_latency_seconds histogram
aiodds_api_latency_seconds_bucket{le="0.1"} 1234
```

### System Metrics
- `process_cpu_seconds_total` - CPU usage
- `process_resident_memory_bytes` - Memory usage
- `go_goroutines` - Concurrent goroutines (Celery workers)

### Custom Business Metrics
- `aiodds_probability_calibrated` - Calibration score per sport
- `aiodds_expected_value_positive` - Count of +EV opportunities
- `aiodds_anomaly_detected_total` - Anomaly event counter

## Logging Strategy

### Log Levels
- **ERROR**: System failures, API failures
- **WARNING**: Data quality issues, fallback scenarios
- **INFO**: Normal operations, predictions made
- **DEBUG**: Detailed debugging information

### Log Format
```json
{
  "timestamp": "2026-12-21T10:00:00Z",
  "level": "INFO",
  "service": "prediction-engine",
  "event": "probability_updated",
  "sport": "basketball",
  "match_id": "NBA_2026_12_21_LAL_BOS_001",
  "probability": 0.65,
  "confidence": 0.89
}
```

## Alerting Rules

### Critical Alerts
| Alert | Condition | Action |
|-------|-----------|--------|
| Database Down | No DB health check | Page on-call |
| API Failure | >5% 5xx errors | Alert DevOps |
| Redis Unavailable | No Redis response | Restart cache |

### Business Alerts
| Alert | Condition | Action |
|-------|-----------|--------|
| No Predictions | No events in 10min | Check ingestion |
| Calibration Drift | Brier > 0.30 | Retrain models |
| Anomaly Spike | >10 anomalies/min | Review models |

## Monitoring Dashboard

Access via:
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (if enabled)
- **Flower**: http://localhost:5555 (Celery monitoring)

### Dashboard Panels
1. **System Health** - Uptime, CPU, memory
2. **API Metrics** - Request rates, latency, errors
3. **Prediction Engine** - Events processed, throughput
4. **Alert Activity** - Value opportunities, anomalies detected
5. **Model Performance** - Calibration, accuracy metrics per sport

## Observability Stack

| Component | Version | Purpose |
|-----------|---------|---------|
| Prometheus | 2.x | Metrics collection |
| Grafana | 10.x | Dashboard visualization |
| Redis | 7.x | Cache, Celery broker |
| Flower | 1.2 | Celery monitoring |
| PostgreSQL | 15.x | Primary database |
| pgAdmin | 8.x | Database administration |

## Incident Response

### Runbook
1. Check `/health/full` endpoint
2. Review recent logs: `docker-compose logs -f`
3. Check Celery status: `docker-compose exec worker celery status`
4. Database health: `docker-compose exec db pg_isready`
5. Redis check: `docker-compose exec cache redis-cli ping`

### Common Issues

| Issue | Diagnosis | Resolution |
|-------|-----------|------------|
| Container restart loop | Memory limits | Increase RAM allocation |
| Database connection error | Network/SSL | Check DATABASE_URL |
| High latency | CPU saturation | Scale workers |
| Missing predictions | Ingestion down | Restart Celery scheduler |

## Production Readiness Checklist

- [x] Health endpoints configured
- [x] Prometheus metrics enabled
- [x] Anomaly detection thresholds set
- [x] Alerting rules defined
- [x] Runbook documented
- [x] Monitoring dashboard available
- [x] Log aggregation configured
- [x] Incident response documented