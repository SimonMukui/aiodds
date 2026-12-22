# AIOdds Data Sources

## Ingestion Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Sport APIs     │    │  Odds Providers  │    │  Historical DB  │
│  (Live Data)    │    │  (Bookmakers)    │    │                 │
└────────┬────────┘    └────────┬─────────┘    └────────┬────────┘
         │                        │                       │
         └────────────────────────┼───────────────────────┘
                                  │
                         ┌────────▼────────┐
                         │  Ingestion API  │
                         │   (Celery Jobs) │
                         └────────┬────────┘
                                  │
                         ┌────────▼────────┐
                         │   Raw Storage     │
                         │   (PostgreSQL)  │
                         └────────┬────────┘
                                  │
                         ┌────────▼────────┐
                         │ Feature Pipeline  │
                         │ (Sport-Specific)  │
                         └────────┬────────┘
                                  │
                         ┌────────▼────────┐
                         │  Processed Data   │
                         │   (PostgreSQL)  │
                         └────────┬────────┘
                                  │
                         ┌────────▼────────┐
                         │   Model Engine  │
                         │  (Predictions)  │
                         └─────────────────┘
```

## Sports Data Providers

### Volleyball
| Source | Type | Access | Notes |
|--------|------|--------|-------|
| FIVB API | Official | Limited | World championships |
| Volleyball World | Live Data | Paid | Professional leagues |
| NCAA Database | Historical | Free | College volleyball |
| Betfair Odds | Live Odds | Paid | Real-time market odds |

### Basketball
| Source | Type | Access | Notes |
|--------|------|--------|-------|
| NBA Stats API | Official | Free/Rate-Limited | NBA games, stats |
| FIBA Live | Official | Limited | International tournaments |
| ESPN API | Unofficial | Free | Multi-league coverage |
| The Odds API | Odds | Paid | Real-time odds feeds |

### Cricket
| Source | Type | Access | Notes |
|--------|------|--------|-------|
| Cricsheet | Ball-by-ball | **FREE** | Exceptional historical data |
| ESPN Cricinfo | Scores | Free | Live scores, commentary |
| ICC Data | Official | Limited | International matches |
| The Odds API | Odds | Paid | Cricket betting markets |

### Soccer
| Source | Type | Access | Notes |
|--------|------|--------|-------|
| API-Football | Multi-league | Paid | Comprehensive coverage |
| Football-Data.org | European | Free | Major European leagues |
| The Odds API | Odds | Paid | Real-time betting odds |

### Baseball
| Source | Type | Access | Notes |
|--------|------|--------|-------|
| MLB Stats API | Official | Free | MLB games, player stats |
| Baseball-Reference | Historical | Free | Extensive historical data |
| The Odds API | Odds | Paid | MLB betting markets |

### Tennis
| Source | Type | Access | Notes |
|--------|------|--------|-------|
| Tennis Abstract | Analytics | Free/Paid | Advanced statistics |
| ATP/WTA | Official | Limited | Tour-level data |
| The Odds API | Odds | Paid | Tennis betting markets |

## Odds Providers

| Provider | Coverage | Reliability | Notes |
|----------|----------|-------------|-------|
| The Odds API | 30+ sports | High | Recommended primary source |
| OddsJam | Multi-market | High | Good for value detection |
| Betfair Exchange | Live markets | High | Exchange odds vs bookmakers |
| Pinnacle | Sharp odds | Very High | Benchmark for efficiency |

## Data Pipeline Stages

1. **Fetch** → API calls to sport/odds providers
2. **Validate** → Data quality checks, schema validation
3. **Store Raw** → PostgreSQL raw tables
4. **Transform** → Feature engineering per sport
5. **Store Processed** → Model-ready feature tables
6. **Version** → Track data versions for reproducibility

## Data Quality Checks

- Schema validation per sport
- Timestamp continuity checks
- Missing data imputation
- Outlier detection (z-score: 3.0σ)
- Historical consistency verification