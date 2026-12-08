"""Initial schema creation.

Revision ID: 0001
Revises:
Create Date: 2024-01-01 00:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '0001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create extension for UUID generation
    op.execute('CREATE EXTENSION IF NOT EXISTS "uuid-ossp"')
    op.execute('CREATE EXTENSION IF NOT EXISTS "pgcrypto"')

    # Sports table
    op.create_table(
        'sports',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('code', sa.String(50), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('code', name='uq_sport_code'),
    )
    op.create_index('ix_sports_code', 'sports', ['code'], unique=True)

    # Competitions table
    op.create_table(
        'competitions',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('sport_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('external_id', sa.String(100), nullable=True),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('short_name', sa.String(50), nullable=True),
        sa.Column('country', sa.String(100), nullable=True),
        sa.Column('category', sa.String(50), nullable=True),
        sa.Column('gender', sa.String(20), nullable=True),
        sa.Column('season', sa.String(20), nullable=True),
        sa.Column('start_date', sa.DateTime(), nullable=True),
        sa.Column('end_date', sa.DateTime(), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['sport_id'], ['sports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('sport_id', 'external_id', name='uq_competition_sport_external'),
    )
    op.create_index('ix_competitions_sport_id', 'competitions', ['sport_id'])
    op.create_index('ix_competitions_sport_season', 'competitions', ['sport_id', 'season'])

    # Venues table
    op.create_table(
        'venues',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('sport_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('external_id', sa.String(100), nullable=True),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('city', sa.String(100), nullable=True),
        sa.Column('country', sa.String(100), nullable=True),
        sa.Column('capacity', sa.Integer(), nullable=True),
        sa.Column('surface', sa.String(50), nullable=True),
        sa.Column('indoor', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('altitude', sa.Integer(), nullable=True),
        sa.Column('timezone', sa.String(50), nullable=True),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['sport_id'], ['sports.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_venues_sport_id', 'venues', ['sport_id'])

    # Teams table
    op.create_table(
        'teams',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('sport_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('external_id', sa.String(100), nullable=True),
        sa.Column('name', sa.String(200), nullable=False),
        sa.Column('short_name', sa.String(50), nullable=True),
        sa.Column('country', sa.String(100), nullable=True),
        sa.Column('gender', sa.String(20), nullable=True),
        sa.Column('is_national', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('venue_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['sport_id'], ['sports.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['venue_id'], ['venues.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('sport_id', 'external_id', name='uq_team_sport_external'),
    )
    op.create_index('ix_teams_sport_id', 'teams', ['sport_id'])
    op.create_index('ix_teams_venue_id', 'teams', ['venue_id'])

    # Players table
    op.create_table(
        'players',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('sport_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('team_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('external_id', sa.String(100), nullable=True),
        sa.Column('first_name', sa.String(100), nullable=False),
        sa.Column('last_name', sa.String(100), nullable=False),
        sa.Column('full_name', sa.String(200), nullable=False),
        sa.Column('date_of_birth', sa.DateTime(), nullable=True),
        sa.Column('nationality', sa.String(100), nullable=True),
        sa.Column('height', sa.Integer(), nullable=True),
        sa.Column('weight', sa.Integer(), nullable=True),
        sa.Column('position', sa.String(50), nullable=True),
        sa.Column('batting_style', sa.String(20), nullable=True),
        sa.Column('bowling_style', sa.String(50), nullable=True),
        sa.Column('is_active', sa.Boolean(), server_default=sa.text('true'), nullable=False),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['sport_id'], ['sports.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['team_id'], ['teams.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('sport_id', 'external_id', name='uq_player_sport_external'),
    )
    op.create_index('ix_players_sport_id', 'players', ['sport_id'])
    op.create_index('ix_players_team_id', 'players', ['team_id'])

    # Matches table
    op.create_table(
        'matches',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('sport_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('competition_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('venue_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('external_id', sa.String(100), nullable=True),
        sa.Column('home_team_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('away_team_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('status', sa.String(20), server_default=sa.text("'scheduled'"), nullable=False),
        sa.Column('match_format', sa.String(50), nullable=True),
        sa.Column('scheduled_start', sa.DateTime(), nullable=False),
        sa.Column('actual_start', sa.DateTime(), nullable=True),
        sa.Column('actual_end', sa.DateTime(), nullable=True),
        sa.Column('current_period', sa.Integer(), nullable=True),
        sa.Column('home_score', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('away_score', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('home_sets_won', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('away_sets_won', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('winner_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('match_data', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['sport_id'], ['sports.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['competition_id'], ['competitions.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['venue_id'], ['venues.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['home_team_id'], ['teams.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['away_team_id'], ['teams.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['winner_id'], ['teams.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('sport_id', 'external_id', name='uq_match_sport_external'),
    )
    op.create_index('ix_matches_sport_id', 'matches', ['sport_id'])
    op.create_index('ix_matches_competition_id', 'matches', ['competition_id'])
    op.create_index('ix_matches_scheduled_start', 'matches', ['scheduled_start'])
    op.create_index('ix_matches_status_sport', 'matches', ['status', 'sport_id'])
    op.create_index('ix_matches_home_team_id', 'matches', ['home_team_id'])
    op.create_index('ix_matches_away_team_id', 'matches', ['away_team_id'])

    # Match Participants table
    op.create_table(
        'match_participants',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('match_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('team_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('is_home', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('lineup', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'"), nullable=False),
        sa.Column('substitutes', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'"), nullable=False),
        sa.Column('coach_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['team_id'], ['teams.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['coach_id'], ['players.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('match_id', 'team_id', name='uq_match_participant'),
    )
    op.create_index('ix_match_participants_match_id', 'match_participants', ['match_id'])

    # Volleyball Match States table
    op.create_table(
        'volleyball_match_states',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('match_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('current_set', sa.Integer(), server_default=sa.text('1'), nullable=False),
        sa.Column('sets_to_win', sa.Integer(), server_default=sa.text('3'), nullable=False),
        sa.Column('max_sets', sa.Integer(), server_default=sa.text('5'), nullable=False),
        sa.Column('deciding_set_points', sa.Integer(), server_default=sa.text('15'), nullable=False),
        sa.Column('regular_set_points', sa.Integer(), server_default=sa.text('25'), nullable=False),
        sa.Column('home_sets_won', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('away_sets_won', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('home_points', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('away_points', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('home_set_scores', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'"), nullable=False),
        sa.Column('away_set_scores', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'"), nullable=False),
        sa.Column('serving_team_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('serve_count', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('home_rotation', sa.Integer(), nullable=True),
        sa.Column('away_rotation', sa.Integer(), nullable=True),
        sa.Column('set_status', sa.String(20), nullable=True),
        sa.Column('home_timeouts', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('away_timeouts', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('technical_timeouts_taken', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'"), nullable=False),
        sa.Column('home_challenges', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('away_challenges', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('is_tiebreak', sa.Boolean(), server_default=sa.text('false'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['serving_team_id'], ['teams.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('match_id', 'current_set', name='uq_vb_match_state_match'),
    )
    op.create_index('ix_volleyball_state_match', 'volleyball_match_states', ['match_id'])
    op.create_index('ix_volleyball_state_match_set', 'volleyball_match_states', ['match_id', 'current_set'], unique=True)

    # Volleyball Set Stats table
    op.create_table(
        'volleyball_set_stats',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('match_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('team_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('set_number', sa.Integer(), nullable=False),
        sa.Column('points_won', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('points_lost', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('attacks_total', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('attacks_kills', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('attacks_errors', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('attacks_blocked', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('serves_total', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('serves_aces', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('serves_errors', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('receptions_total', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('receptions_perfect', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('receptions_good', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('receptions_poor', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('reception_errors', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('blocks_total', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('blocks_kills', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('blocks_touches', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('digs_total', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('digs_excellent', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('digs_good', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('rotation_stats', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['team_id'], ['teams.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('match_id', 'team_id', 'set_number', name='uq_vb_set_stats'),
    )
    op.create_index('ix_vb_set_stats_match_id', 'volleyball_set_stats', ['match_id'])
    op.create_index('ix_vb_set_stats_match_team', 'volleyball_set_stats', ['match_id', 'team_id'])

    # Volleyball Match Events table (simple schema for live ingestion pipeline)
    op.create_table(
        'volleyball_match_events',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('match_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('event_type', sa.String(50), nullable=False),
        sa.Column('period', sa.Integer(), nullable=False, server_default=sa.text('1')),
        sa.Column('timestamp_seconds', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('team', sa.String(10), nullable=True),
        sa.Column('player_name', sa.String(100), nullable=True),
        sa.Column('details', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_volleyball_events_match_period', 'volleyball_match_events', ['match_id', 'period'])
    op.create_index('ix_volleyball_events_type', 'volleyball_match_events', ['event_type'])

    # Volleyball Team Ratings table (Elo-based ratings, 1500 scale)
    op.create_table(
        'volleyball_team_ratings',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('team_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('competition_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('season', sa.String(20), nullable=True),
        sa.Column('overall_rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('attack_rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('serve_rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('block_rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('reception_rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('defense_rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('home_rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('away_rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('first_set_rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('deciding_set_rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('rotation_ratings', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('recent_form', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'[]'"), nullable=False),
        sa.Column('form_rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('matches_analyzed', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('rating_confidence', sa.Float(), server_default=sa.text('0.5'), nullable=False),
        sa.Column('rating', sa.Float(), server_default=sa.text('1500.0'), nullable=False),
        sa.Column('volatility', sa.Float(), server_default=sa.text('200.0'), nullable=False),
        sa.Column('confidence', sa.Float(), server_default=sa.text('0.5'), nullable=False),
        sa.Column('matches_played', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('wins', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('losses', sa.Integer(), server_default=sa.text('0'), nullable=False),
        sa.Column('win_rate', sa.Float(), server_default=sa.text('0.0'), nullable=False),
        sa.Column('metadata', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['team_id'], ['teams.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['competition_id'], ['competitions.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('team_id', name='uq_vb_team_rating_team_id'),
    )
    op.create_index('ix_vb_team_rating_team_id', 'volleyball_team_ratings', ['team_id'])

    # Insert default sports
    op.execute("""
        INSERT INTO sports (code, name, description, is_active) VALUES
        ('volleyball', 'Volleyball', 'Indoor and beach volleyball', true),
        ('basketball', 'Basketball', 'Professional and collegiate basketball', true),
        ('cricket', 'Cricket', 'Test, ODI, and T20 cricket', true)
        ON CONFLICT (code) DO NOTHING
    """)

    # ========================================
    # ODDS AND OPPORTUNITY TABLES
    # ========================================

    op.create_table(
        'odds',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('match_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('bookmaker', sa.String(50), nullable=False),
        sa.Column('market_type', sa.String(50), nullable=False),
        sa.Column('selection', sa.String(50), nullable=False),
        sa.Column('odds', sa.Float(), nullable=False),
        sa.Column('handicap', sa.Float(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('sample_size', sa.Integer(), nullable=True),
        sa.Column('margin', sa.Float(), nullable=True),
        sa.Column('raw_data', postgresql.JSONB(astext_type=sa.Text()), server_default=sa.text("'{}'"), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_odds_match_bookmaker_market', 'odds', ['match_id', 'bookmaker', 'market_type'])
    op.create_index('ix_odds_match_market_selection', 'odds', ['match_id', 'market_type', 'selection'])
    op.create_index('ix_odds_timestamp', 'odds', ['timestamp'])
    op.create_index('ix_odds_created_at', 'odds', ['created_at'])

    op.create_table(
        'odds_history',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('match_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('bookmaker', sa.String(50), nullable=False),
        sa.Column('market_type', sa.String(50), nullable=False),
        sa.Column('selection', sa.String(50), nullable=False),
        sa.Column('odds', sa.Float(), nullable=False),
        sa.Column('change_pct', sa.Float(), nullable=True),
        sa.Column('timestamp', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_odds_history_match_timestamp', 'odds_history', ['match_id', 'timestamp'])
    op.create_index('ix_odds_history_bookmaker', 'odds_history', ['bookmaker'])

    op.create_table(
        'opportunities',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('match_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('odds_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('market_type', sa.String(50), nullable=False),
        sa.Column('selection', sa.String(50), nullable=False),
        sa.Column('model_probability', sa.Float(), nullable=False),
        sa.Column('model_implied_odds', sa.Float(), nullable=False),
        sa.Column('bookmaker_odds', sa.Float(), nullable=False),
        sa.Column('bookmaker_implied_prob', sa.Float(), nullable=False),
        sa.Column('expected_value', sa.Float(), nullable=False),
        sa.Column('edge_percentage', sa.Float(), nullable=False),
        sa.Column('optimal_stake', sa.Float(), nullable=False),
        sa.Column('expected_return', sa.Float(), nullable=False),
        sa.Column('bookmaker', sa.String(50), nullable=False),
        sa.Column('handicap', sa.Float(), nullable=True),
        sa.Column('alert_type', sa.String(50), nullable=False),
        sa.Column('status', sa.String(20), nullable=False, server_default=sa.text("'detected'")),
        sa.Column('detected_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('activated_at', sa.DateTime(), nullable=True),
        sa.Column('expired_at', sa.DateTime(), nullable=True),
        sa.Column('context', postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'")),
        sa.Column('confidence_score', sa.Float(), nullable=False, server_default=sa.text('0.5')),
        sa.Column('strength_multiplier', sa.Float(), nullable=False, server_default=sa.text('1.0')),
        sa.Column('version', sa.Integer(), nullable=False, server_default=sa.text('1')),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()'), onupdate=sa.text('now()')),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['odds_id'], ['odds.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_opportunities_match_status', 'opportunities', ['match_id', 'status'])
    op.create_index('ix_opportunities_detection', 'opportunities', ['detected_at', 'alert_type'])
    op.create_index('ix_opportunities_value', 'opportunities', ['expected_value', 'status'])

    # ========================================
    # ALERT TABLES
    # ========================================

    op.create_table(
        'alerts',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('match_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('alert_type', sa.String(50), nullable=False),
        sa.Column('level', sa.String(20), nullable=False, server_default=sa.text("'info'")),
        sa.Column('title', sa.String(200), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('details', postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'")),
        sa.Column('opportunity_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('status', sa.String(20), nullable=False, server_default=sa.text("'new'")),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('sent_at', sa.DateTime(), nullable=True),
        sa.Column('acknowledged_by', sa.String(50), nullable=True),
        sa.Column('acknowledged_at', sa.DateTime(), nullable=True),
        sa.Column('dismissed_at', sa.DateTime(), nullable=True),
        sa.Column('expires_at', sa.DateTime(), nullable=True),
        sa.Column('channels', postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'")),
        sa.Column('sport_id', sa.String(20), nullable=True),
        sa.Column('competition_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('bookmaker', sa.String(50), nullable=True),
        sa.Column('version', sa.Integer(), nullable=False, server_default=sa.text('1')),
        sa.ForeignKeyConstraint(['match_id'], ['matches.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['opportunity_id'], ['opportunities.id'], ondelete='SET NULL'),
        sa.ForeignKeyConstraint(['competition_id'], ['competitions.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_alerts_type_level_status', 'alerts', ['alert_type', 'level', 'status'])
    op.create_index('ix_alerts_match_created', 'alerts', ['match_id', 'created_at'])
    op.create_index('ix_alerts_sport_status', 'alerts', ['sport_id', 'status'])

    # ========================================
    # BACKTESTING TABLES
    # ========================================

    op.create_table(
        'backtest_runs',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('model_type', sa.String(50), nullable=False),
        sa.Column('sport_code', sa.String(20), nullable=False),
        sa.Column('start_date', sa.DateTime(), nullable=False),
        sa.Column('end_date', sa.DateTime(), nullable=False),
        sa.Column('parameters', postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'")),
        sa.Column('status', sa.String(20), nullable=False, server_default=sa.text("'pending'")),
        sa.Column('started_at', sa.DateTime(), nullable=True),
        sa.Column('completed_at', sa.DateTime(), nullable=True),
        sa.Column('error_message', sa.String(), nullable=True),
        sa.Column('total_matches', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('total_opportunities_detected', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('opportunities_taken', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('wins', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('losses', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('win_rate', sa.Float(), nullable=False, server_default=sa.text('0.0')),
        sa.Column('total_stake', sa.Float(), nullable=False, server_default=sa.text('0.0')),
        sa.Column('total_return', sa.Float(), nullable=False, server_default=sa.text('0.0')),
        sa.Column('profit_loss', sa.Float(), nullable=False, server_default=sa.text('0.0')),
        sa.Column('roi', sa.Float(), nullable=False, server_default=sa.text('0.0')),
        sa.Column('avg_odd', sa.Float(), nullable=False, server_default=sa.text('0.0')),
        sa.Column('brier_score', sa.Float(), nullable=True),
        sa.Column('log_loss', sa.Float(), nullable=True),
        sa.Column('results_path', sa.String(), nullable=True),
        sa.Column('summary_path', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()'), onupdate=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_backtest_sport_status', 'backtest_runs', ['sport_code', 'status'])
    op.create_index('ix_backtest_created_at', 'backtest_runs', ['created_at'])

    op.create_table(
        'backtest_matches',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('run_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('match_external_id', sa.String(100), nullable=False),
        sa.Column('market_type', sa.String(50), nullable=False),
        sa.Column('selection', sa.String(50), nullable=False),
        sa.Column('bookmaker', sa.String(50), nullable=False),
        sa.Column('odds_at_entry', sa.Float(), nullable=False),
        sa.Column('stake', sa.Float(), nullable=False),
        sa.Column('predicted_winner', sa.String(50), nullable=True),
        sa.Column('actual_winner', sa.String(50), nullable=True),
        sa.Column('was_correct', sa.Boolean(), nullable=True),
        sa.Column('return_value', sa.Float(), nullable=True),
        sa.Column('entry_time', sa.DateTime(), nullable=True),
        sa.Column('exit_time', sa.DateTime(), nullable=True),
        sa.Column('model_confidence', sa.Float(), nullable=True),
        sa.Column('expected_value', sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(['run_id'], ['backtest_runs.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_backtest_matches_run_selection', 'backtest_matches', ['run_id', 'selection'])
    op.create_index('ix_backtest_matches_correct', 'backtest_matches', ['was_correct'])

    op.create_table(
        'model_performance',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('model_type', sa.String(50), nullable=False),
        sa.Column('sport_code', sa.String(20), nullable=False),
        sa.Column('period_start', sa.DateTime(), nullable=False),
        sa.Column('period_end', sa.DateTime(), nullable=False),
        sa.Column('total_predictions', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('correct_predictions', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('accuracy', sa.Float(), nullable=False, server_default=sa.text('0.0')),
        sa.Column('brier_score', sa.Float(), nullable=True),
        sa.Column('calibration_error', sa.Float(), nullable=True),
        sa.Column('confidence_interval_lower', sa.Float(), nullable=True),
        sa.Column('confidence_interval_upper', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_model_perf_model_sport_period', 'model_performance', ['model_type', 'sport_code', 'period_start'])
    op.create_index('ix_model_perf_sport', 'model_performance', ['sport_code'])

    op.create_table(
        'users',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('email', sa.String(255), nullable=False, unique=True),
        sa.Column('username', sa.String(100), nullable=True, unique=True),
        sa.Column('password_hash', sa.String(), nullable=True),
        sa.Column('oauth_provider', sa.String(50), nullable=True),
        sa.Column('oauth_subject', sa.String(255), nullable=True),
        sa.Column('full_name', sa.String(255), nullable=True),
        sa.Column('avatar_url', sa.String(), nullable=True),
        sa.Column('role', sa.String(20), nullable=False, server_default=sa.text("'viewer'")),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('is_verified', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('api_key', sa.String(), nullable=True),
        sa.Column('api_key_active', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('last_login_at', sa.DateTime(), nullable=True),
        sa.Column('login_count', sa.Integer(), nullable=False, server_default=sa.text('0')),
        sa.Column('preferences', sa.String(), nullable=True),
        sa.Column('notify_on_value_opportunities', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('notify_on_sharp_movements', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.Column('notify_on_set_shocks', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('notify_on_game_shocks', sa.Boolean(), nullable=False, server_default=sa.text('false')),
        sa.Column('refresh_token', sa.String(), nullable=True),
        sa.Column('refresh_token_expires_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.text('now()'), onupdate=sa.text('now()')),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_users_email', 'users', ['email'])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_table('users')
    op.drop_table('model_performance')
    op.drop_table('backtest_matches')
    op.drop_table('backtest_runs')
    op.drop_table('alerts')
    op.drop_table('opportunities')
    op.drop_table('odds_history')
    op.drop_table('odds')
    op.drop_table('volleyball_team_ratings')
    op.drop_table('volleyball_match_events')
    op.drop_table('volleyball_set_stats')
    op.drop_table('volleyball_match_states')
    op.drop_table('match_participants')
    op.drop_table('matches')
    op.drop_table('players')
    op.drop_table('teams')
    op.drop_table('venues')
    op.drop_table('competitions')
    op.drop_table('sports')

    # Drop extensions (optional, might be used by other schemas)
    # op.execute('DROP EXTENSION IF EXISTS "uuid-ossp"')
    # op.execute('DROP EXTENSION IF EXISTS "pgcrypto"')