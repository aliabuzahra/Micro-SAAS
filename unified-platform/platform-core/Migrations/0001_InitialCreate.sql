-- Initial Migration for Unified Platform
-- This migration creates all shared platform tables and application-specific tables

-- Platform Core Tables

-- Tenants
CREATE TABLE IF NOT EXISTS "Tenants" (
    "Id" SERIAL PRIMARY KEY,
    "Name" VARCHAR(255) NOT NULL,
    "ApiKey" VARCHAR(255) NOT NULL,
    "CreatedAt" TIMESTAMP NOT NULL,
    "UpdatedAt" TIMESTAMP
);

CREATE UNIQUE INDEX IF NOT EXISTS "IX_Tenants_Name" ON "Tenants" ("Name");
CREATE UNIQUE INDEX IF NOT EXISTS "IX_Tenants_ApiKey" ON "Tenants" ("ApiKey");

-- Platform Users
CREATE TABLE IF NOT EXISTS "PlatformUsers" (
    "Id" SERIAL PRIMARY KEY,
    "TenantId" INTEGER NOT NULL,
    "Email" VARCHAR(255) NOT NULL,
    "PasswordHash" VARCHAR(255) NOT NULL,
    "Name" VARCHAR(255),
    "CreatedAt" TIMESTAMP NOT NULL,
    "LastLoginAt" TIMESTAMP,
    CONSTRAINT "FK_PlatformUsers_Tenants_TenantId" FOREIGN KEY ("TenantId") REFERENCES "Tenants" ("Id") ON DELETE CASCADE
);

CREATE UNIQUE INDEX IF NOT EXISTS "IX_PlatformUsers_TenantId_Email" ON "PlatformUsers" ("TenantId", "Email");
CREATE INDEX IF NOT EXISTS "IX_PlatformUsers_TenantId" ON "PlatformUsers" ("TenantId");

-- Subscriptions
CREATE TABLE IF NOT EXISTS "Subscriptions" (
    "Id" SERIAL PRIMARY KEY,
    "TenantId" INTEGER NOT NULL,
    "PlanType" VARCHAR(50) NOT NULL,
    "Status" VARCHAR(50) NOT NULL,
    "CurrentPeriodStart" TIMESTAMP,
    "CurrentPeriodEnd" TIMESTAMP,
    "StripeSubscriptionId" VARCHAR(255),
    "StripeCustomerId" VARCHAR(255),
    "CreatedAt" TIMESTAMP NOT NULL,
    "UpdatedAt" TIMESTAMP,
    CONSTRAINT "FK_Subscriptions_Tenants_TenantId" FOREIGN KEY ("TenantId") REFERENCES "Tenants" ("Id") ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS "IX_Subscriptions_TenantId" ON "Subscriptions" ("TenantId");

-- Usage Tracking
CREATE TABLE IF NOT EXISTS "UsageTracking" (
    "Id" SERIAL PRIMARY KEY,
    "TenantId" INTEGER NOT NULL,
    "ApplicationName" VARCHAR(100) NOT NULL,
    "MetricType" VARCHAR(100) NOT NULL,
    "Count" INTEGER NOT NULL DEFAULT 0,
    "PeriodStart" TIMESTAMP,
    "PeriodEnd" TIMESTAMP,
    "CreatedAt" TIMESTAMP NOT NULL,
    CONSTRAINT "FK_UsageTracking_Tenants_TenantId" FOREIGN KEY ("TenantId") REFERENCES "Tenants" ("Id") ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS "IX_UsageTracking_TenantId" ON "UsageTracking" ("TenantId");
CREATE INDEX IF NOT EXISTS "IX_UsageTracking_TenantId_ApplicationName_MetricType" ON "UsageTracking" ("TenantId", "ApplicationName", "MetricType");

-- Invoices
CREATE TABLE IF NOT EXISTS "Invoices" (
    "Id" SERIAL PRIMARY KEY,
    "TenantId" INTEGER NOT NULL,
    "Amount" DECIMAL(10,2) NOT NULL,
    "Status" VARCHAR(50) NOT NULL,
    "DueDate" TIMESTAMP,
    "PaidAt" TIMESTAMP,
    "StripeInvoiceId" VARCHAR(255),
    "StripePaymentIntentId" VARCHAR(255),
    "CreatedAt" TIMESTAMP NOT NULL,
    CONSTRAINT "FK_Invoices_Tenants_TenantId" FOREIGN KEY ("TenantId") REFERENCES "Tenants" ("Id") ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS "IX_Invoices_TenantId" ON "Invoices" ("TenantId");

-- API Keys
CREATE TABLE IF NOT EXISTS "ApiKeys" (
    "Id" SERIAL PRIMARY KEY,
    "TenantId" INTEGER NOT NULL,
    "KeyHash" VARCHAR(255) NOT NULL,
    "Name" VARCHAR(255),
    "CreatedAt" TIMESTAMP NOT NULL,
    "LastUsedAt" TIMESTAMP,
    "IsActive" BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT "FK_ApiKeys_Tenants_TenantId" FOREIGN KEY ("TenantId") REFERENCES "Tenants" ("Id") ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS "IX_ApiKeys_TenantId" ON "ApiKeys" ("TenantId");
CREATE INDEX IF NOT EXISTS "IX_ApiKeys_KeyHash" ON "ApiKeys" ("KeyHash");

-- Application-Specific Tables (Namespaced)

-- Football Players: Matches
CREATE TABLE IF NOT EXISTS "fp_matches" (
    "Id" SERIAL PRIMARY KEY,
    "TenantId" INTEGER NOT NULL,
    "CreatorId" INTEGER NOT NULL,
    "VenueId" INTEGER,
    "City" VARCHAR(255) NOT NULL,
    "Location" JSONB NOT NULL,
    "DateTime" TIMESTAMP NOT NULL,
    "RequiredPlayers" INTEGER NOT NULL,
    "Status" VARCHAR(50) NOT NULL,
    "CreatedAt" TIMESTAMP NOT NULL,
    CONSTRAINT "FK_fp_matches_Tenants_TenantId" FOREIGN KEY ("TenantId") REFERENCES "Tenants" ("Id") ON DELETE CASCADE,
    CONSTRAINT "FK_fp_matches_PlatformUsers_CreatorId" FOREIGN KEY ("CreatorId") REFERENCES "PlatformUsers" ("Id") ON DELETE CASCADE,
    CONSTRAINT "FK_fp_matches_fp_venues_VenueId" FOREIGN KEY ("VenueId") REFERENCES "fp_venues" ("Id") ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS "IX_fp_matches_TenantId" ON "fp_matches" ("TenantId");
CREATE INDEX IF NOT EXISTS "IX_fp_matches_CreatorId" ON "fp_matches" ("CreatorId");

-- Football Players: Match Players
CREATE TABLE IF NOT EXISTS "fp_match_players" (
    "MatchId" INTEGER NOT NULL,
    "UserId" INTEGER NOT NULL,
    "JoinedAt" TIMESTAMP NOT NULL,
    CONSTRAINT "PK_fp_match_players" PRIMARY KEY ("MatchId", "UserId"),
    CONSTRAINT "FK_fp_match_players_fp_matches_MatchId" FOREIGN KEY ("MatchId") REFERENCES "fp_matches" ("Id") ON DELETE CASCADE,
    CONSTRAINT "FK_fp_match_players_PlatformUsers_UserId" FOREIGN KEY ("UserId") REFERENCES "PlatformUsers" ("Id") ON DELETE CASCADE
);

-- Football Players: Ratings
CREATE TABLE IF NOT EXISTS "fp_ratings" (
    "Id" SERIAL PRIMARY KEY,
    "TenantId" INTEGER NOT NULL,
    "MatchId" INTEGER NOT NULL,
    "FromUserId" INTEGER NOT NULL,
    "ToUserId" INTEGER NOT NULL,
    "Stars" INTEGER NOT NULL,
    "CreatedAt" TIMESTAMP NOT NULL,
    CONSTRAINT "CK_FpRating_Stars" CHECK ("Stars" >= 1 AND "Stars" <= 5),
    CONSTRAINT "FK_fp_ratings_Tenants_TenantId" FOREIGN KEY ("TenantId") REFERENCES "Tenants" ("Id") ON DELETE CASCADE,
    CONSTRAINT "FK_fp_ratings_fp_matches_MatchId" FOREIGN KEY ("MatchId") REFERENCES "fp_matches" ("Id") ON DELETE CASCADE,
    CONSTRAINT "FK_fp_ratings_PlatformUsers_FromUserId" FOREIGN KEY ("FromUserId") REFERENCES "PlatformUsers" ("Id") ON DELETE CASCADE,
    CONSTRAINT "FK_fp_ratings_PlatformUsers_ToUserId" FOREIGN KEY ("ToUserId") REFERENCES "PlatformUsers" ("Id") ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS "IX_fp_ratings_TenantId" ON "fp_ratings" ("TenantId");

-- Football Players: Venues
CREATE TABLE IF NOT EXISTS "fp_venues" (
    "Id" SERIAL PRIMARY KEY,
    "TenantId" INTEGER NOT NULL,
    "Name" VARCHAR(255) NOT NULL,
    "City" VARCHAR(255) NOT NULL,
    "Location" JSONB NOT NULL,
    "IsActive" BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT "FK_fp_venues_Tenants_TenantId" FOREIGN KEY ("TenantId") REFERENCES "Tenants" ("Id") ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS "IX_fp_venues_TenantId" ON "fp_venues" ("TenantId");

-- Queues: Queues
CREATE TABLE IF NOT EXISTS "q_queues" (
    "Id" SERIAL PRIMARY KEY,
    "TenantId" INTEGER NOT NULL,
    "Name" VARCHAR(255) NOT NULL,
    "TtlSeconds" INTEGER,
    "IsPaused" BOOLEAN NOT NULL DEFAULT FALSE,
    "CreatedAt" TIMESTAMP NOT NULL,
    "UpdatedAt" TIMESTAMP,
    CONSTRAINT "FK_q_queues_Tenants_TenantId" FOREIGN KEY ("TenantId") REFERENCES "Tenants" ("Id") ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS "IX_q_queues_TenantId" ON "q_queues" ("TenantId");
CREATE INDEX IF NOT EXISTS "IX_q_queues_Name" ON "q_queues" ("Name");

-- Queues: Queue Entries
CREATE TABLE IF NOT EXISTS "q_queue_entries" (
    "Id" SERIAL PRIMARY KEY,
    "QueueId" INTEGER NOT NULL,
    "TenantId" INTEGER NOT NULL,
    "EntryData" JSONB,
    "State" VARCHAR(50) NOT NULL,
    "JoinedAt" TIMESTAMP,
    "ReleasedAt" TIMESTAMP,
    "ExpiresAt" TIMESTAMP,
    "CreatedAt" TIMESTAMP NOT NULL,
    "UpdatedAt" TIMESTAMP,
    CONSTRAINT "FK_q_queue_entries_q_queues_QueueId" FOREIGN KEY ("QueueId") REFERENCES "q_queues" ("Id") ON DELETE CASCADE,
    CONSTRAINT "FK_q_queue_entries_Tenants_TenantId" FOREIGN KEY ("TenantId") REFERENCES "Tenants" ("Id") ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS "IX_q_queue_entries_QueueId" ON "q_queue_entries" ("QueueId");
CREATE INDEX IF NOT EXISTS "IX_q_queue_entries_TenantId" ON "q_queue_entries" ("TenantId");
CREATE INDEX IF NOT EXISTS "IX_q_queue_entries_State" ON "q_queue_entries" ("State");
