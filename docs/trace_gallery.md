# Agent Trace Gallery

## Challenge 1: Microsoft Profile

The agent used `company_profile`, `financial_data_api`, and `news_sentiment`. This is efficient because a profile does not need filings unless risk analysis is requested.

## Challenge 3: Tesla Risk Assessment

The agent added `sec_filing_search` and `earnings_transcript` before sentiment. This demonstrates source hierarchy: official risk factors anchor the analysis, while news tone supplies context.

## Challenge 4: Cloud Comparison

The agent planned around AMZN, GOOGL, and MSFT, then added `peer_comparison`. This shows multi-company normalization rather than isolated summaries.

## Challenge 6: Ambiguous Banks Query

The query analyzer marked the request as high ambiguity and documented assumptions. The agent narrowed scope to large US diversified banks using JPMorgan as the anchor.

## Challenge 8: NVIDIA Degradation

The run simulates financial and SEC tool failures. Fallback chains keep the report available, and degraded step counts preserve auditability.
