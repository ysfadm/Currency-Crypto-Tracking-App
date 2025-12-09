# 🔧 Configuration Guide

Quick reference for customizing the Currency & Cryptocurrency Tracking Application.

---

## 🎯 Edit Configuration

**File:** `Currency–Crypto-Tracking-App.py` (Lines 175-205)

All customizable settings are in the `CurrencyCryptoTracker` class at the top of the main code.

---

## 1️⃣ Add/Remove Cryptocurrencies

**Lines 175-189**

```python
POPULAR_CRYPTOS = [
    'bitcoin',           # Edit: add/remove crypto IDs
    'ethereum',
    'cardano',
    # ... 12 more by default
]
```

**Popular CoinGecko IDs:**
bitcoin, ethereum, ripple, cardano, polkadot, solana, dogecoin, litecoin, chainlink, uniswap, polygon, avalanche-2, cosmos, tron, stellar, monero, eos, vechain, algorand, binancecoin

**Complete list:** https://api.coingecko.com/api/v3/coins/list

---

## 2️⃣ Add/Remove Currency Pairs

**Lines 190-204**

```python
CURRENCY_PAIRS = [
    ('USD', 'EUR'),      # Edit: add/remove pairs
    ('USD', 'GBP'),
    # ... 13 more by default
]
```

**Common codes:** USD, EUR, GBP, JPY, CHF, CAD, AUD, CNY, INR, MXN, BRL, RUB, KRW, SGD, HKD, NZD

---

## 3️⃣ Change Update Interval

**Line 205**

```python
UPDATE_INTERVAL = 30    # seconds (15-60 recommended)
```

- **15s:** Fast updates (active trading)
- **30s:** Balanced (default)
- **60s+:** Slow updates (casual monitoring)

---

## 📋 Quick Examples

**Example 1: Top 5 Cryptos**

```python
POPULAR_CRYPTOS = ['bitcoin', 'ethereum', 'cardano', 'solana', 'ripple']
```

**Example 2: USD Only**

```python
CURRENCY_PAIRS = [
    ('USD', 'EUR'), ('USD', 'GBP'), ('USD', 'JPY'),
    ('USD', 'CHF'), ('USD', 'AUD')
]
```

**Example 3: Fast Updates**

```python
UPDATE_INTERVAL = 15
POPULAR_CRYPTOS = ['bitcoin', 'ethereum', 'cardano']
CURRENCY_PAIRS = [('USD', 'EUR'), ('USD', 'GBP')]
```

---

## ⚠️ Important Notes

- Use lowercase for crypto IDs
- Use uppercase for currency codes
- Use proper Python syntax (quotes, commas, brackets)
- Restart app after changes
- Avoid duplicate entries

---

## 🔄 Reset to Defaults

```python
POPULAR_CRYPTOS = [
    'bitcoin', 'ethereum', 'cardano', 'solana', 'ripple',
    'polkadot', 'dogecoin', 'litecoin', 'bitcoin-cash', 'chainlink',
    'uniswap', 'polygon', 'avalanche-2', 'cosmos', 'tron'
]

CURRENCY_PAIRS = [
    ('USD', 'EUR'), ('USD', 'GBP'), ('USD', 'JPY'), ('USD', 'CHF'),
    ('USD', 'CAD'), ('USD', 'AUD'), ('USD', 'CNY'), ('USD', 'INR'),
    ('USD', 'MXN'), ('EUR', 'GBP'), ('EUR', 'JPY'), ('EUR', 'CHF'),
    ('GBP', 'JPY'), ('AUD', 'NZD')
]

UPDATE_INTERVAL = 30
```

---

## 📖 More Information

See **README.md** for complete documentation and examples.

---

🎉 **Tip:** Make changes, save, restart app - that's it!
