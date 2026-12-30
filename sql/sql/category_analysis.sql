-- Social media content reactions: every query behind the README findings.
-- PostgreSQL 14+.
--
-- Load the cleaned CSV first:
--   CREATE TABLE content_reactions (
--       content_id    text,
--       reaction_type text,
--       reacted_at    timestamp,
--       month_label   text,
--       content_type  text,
--       category      text,
--       sentiment     text,
--       score         integer
--   );
--   \copy content_reactions FROM 'data/content_reactions_clean.csv' CSV HEADER;


-- 1. Sanity checks: row count, unique items, date range
SELECT count(*) AS reactions,
       count(DISTINCT content_id) AS content_items,
       min(reacted_at)::date AS first_reaction,
       max(reacted_at)::date AS last_reaction
FROM content_reactions;

-- 2. Categories by total score and by number of reactions
SELECT category,
       count(*)                AS reactions,
       sum(score)              AS total_score,
       round(avg(score), 2)    AS avg_score_per_reaction
FROM content_reactions
GROUP BY category
ORDER BY total_score DESC;

-- 3. Same ranking on reaction count, to check the two measures agree
SELECT category, count(*) AS reactions
FROM content_reactions
GROUP BY category
ORDER BY reactions DESC
LIMIT 10;

-- 4. Does the leader win on intensity or on reach?
--    avg_score_per_reaction near-identical across categories means reach.
SELECT category,
       count(*)             AS reactions,
       round(avg(score), 2) AS avg_score,
       round(stddev(score), 2) AS score_sd
FROM content_reactions
GROUP BY category
ORDER BY avg_score DESC;

-- 5. Sentiment mix overall
SELECT sentiment,
       count(*) AS reactions,
       round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS pct
FROM content_reactions
GROUP BY sentiment
ORDER BY reactions DESC;

-- 6. Does content type move sentiment?
SELECT content_type,
       count(*) AS reactions,
       round(100.0 * count(*) FILTER (WHERE sentiment = 'positive') / count(*), 1) AS pct_positive,
       round(100.0 * count(*) FILTER (WHERE sentiment = 'negative') / count(*), 1) AS pct_negative,
       round(100.0 * count(*) FILTER (WHERE sentiment = 'neutral')  / count(*), 1) AS pct_neutral
FROM content_reactions
GROUP BY content_type
ORDER BY reactions DESC;

-- 7. Monthly volume, to check no month distorts the category totals
SELECT date_trunc('month', reacted_at)::date AS month,
       count(*) AS reactions
FROM content_reactions
GROUP BY 1
ORDER BY 1;

-- 8. Reactions per content item: is any single post carrying a category?
SELECT category,
       content_id,
       count(*) AS reactions
FROM content_reactions
GROUP BY category, content_id
ORDER BY reactions DESC
LIMIT 20;

-- 9. Reaction type by category, the next question worth answering
SELECT category,
       reaction_type,
       count(*) AS reactions
FROM content_reactions
GROUP BY category, reaction_type
ORDER BY category, reactions DESC;
