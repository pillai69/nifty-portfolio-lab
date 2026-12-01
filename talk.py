import re

import pandas as pd

from data import load_benchmark

IST = "Asia/Kolkata"
CREATOR = "Anant Aravind Pillai"

def _norm(text):
    # Lower case, drop apostrophes and punctuation, so "How's it going?!" becomes "hows it going"
    t = text.lower().replace("'", "").replace("\u2019", "")
    return " ".join(re.sub(r"[^a-z0-9& ]+", " ", t).split())

def _pick(options, n):
    return options[n % len(options)]

# ---------- Small talk ----------
GREETING = re.compile(r"^(hello|hi|hey|hii+|heyy+|hiya|yo|sup|hola|namaste|namaskar|greetings|good (morning|afternoon|evening))"
                      r"( there| everyone| assistant| bot| buddy| friend| ai)?$")
HOW_ARE_YOU = re.compile(r"^((hello|hi|hey) )?(how are you|how r u|how are you doing|hows it going|how is it going|"
                         r"how do you do|whats up|wassup|how have you been)( today| doing)?$")
THANKS = re.compile(r"^(thanks|thank you|thankyou|thx|ty|cheers|many thanks|appreciate it|thanks a lot|thank you so much|"
                    r"thanks so much|thank you very much)( assistant| bot)?$")
BYE = re.compile(r"^(bye|goodbye|bye bye|see you|see ya|cya|see you later|talk later|take care|good night|gn)$")
WHO = re.compile(r"(^|\b)(who are you|what are you|who r u|your name|what is your name|whats your name|introduce yourself|"
                 r"tell me about yourself|what should i call you)\b")
MAKER = re.compile(r"\b(who (made|built|created|developed|designed|owns|wrote) (you|this|it|the (app|dashboard|site|website|assistant))|"
                   r"who is your (creator|developer|owner|maker)|who is behind this)\b")
CAPS = re.compile(r"^(help|help me|what can you do|what do you do|how can you help( me)?|how do you work|how to use( this)?|"
                  r"what can i ask( you)?|what should i ask|options|features|commands|examples?|show me examples?|"
                  r"what can you help me with|what are your features)$")
ACK = re.compile(r"^(ok|okay|k|kk|cool|nice|great|awesome|good|fine|alright|got it|i see|understood|perfect|wow|amazing|"
                 r"interesting|hmm+|oh|ah|ohh|i understand|makes sense|noted)( thanks| thank you)?$")
YES = re.compile(r"^(yes|yeah|yep|yup|sure|please|of course|ok sure|yes please|go ahead)$")
NO = re.compile(r"^(no|nope|nah|not now|no thanks|no thank you|maybe later)$")
PRAISE = re.compile(r"\b(you are|youre|ur|u r) (so |really |very )?(great|good|awesome|amazing|smart|helpful|cool|nice|the best|brilliant|"
                    r"clever|impressive)\b|\b(good job|well done|nice work|great job|love (it|this)|i love you)\b")
ANGER = re.compile(r"\b(you are|youre|ur|u r) (so |really |very )?(stupid|dumb|useless|bad|terrible|trash|worst|annoying)\b|"
                   r"\b(this is|thats) (bad|useless|wrong|stupid|terrible)\b|\b(bad bot|useless bot|worst bot)\b")
SORRY = re.compile(r"^(sorry|my bad|oops|apologies|i am sorry|im sorry)$")
JOKE = re.compile(r"\b(joke|make me laugh|something funny|funny)\b")
ARE_YOU = re.compile(r"\b(are you|r u|is this) (a |an )?(human|real|bot|ai|robot|chatgpt|gemini|claude|person|machine|alive)\b")
DATE = re.compile(r"\b(what (is )?(the )?(date|day)( is it)?( today)?|todays date|what day is it|which day is it today|date today)\b")
TIME = re.compile(r"\b(what time is it|current time|time now|what is the time|whats the time)\b")
MARKET_OPEN = re.compile(r"\b(is the (stock )?market (open|closed)|market (hours|timings|timing)|trading hours|"
                         r"when does the market (open|close)|is nse open|is the nse open)\b")

JOKES = [
    "Why did the investor bring a ladder to the market? They heard prices were going up.",
    "I told my portfolio it needed more diversification. It said it already felt spread thin.",
    "An economist is someone who will tell you tomorrow why the things they predicted yesterday did not happen today.",
]

def market_status():
    now = pd.Timestamp.now(tz=IST)
    open_now = now.weekday() < 5 and (now.hour, now.minute) >= (9, 15) and (now.hour, now.minute) < (15, 30)
    clock = f"{now:%I:%M %p}".lstrip("0").lower()
    if open_now:
        return (f"The NSE should be open right now. It is {clock} in India, and the regular session runs from "
                "9:15 am to 3:30 pm on weekdays. I do not track exchange holidays.")
    return (f"The NSE should be closed right now. It is {clock} in India, and the regular session runs from "
            "9:15 am to 3:30 pm on weekdays. I do not track exchange holidays.")

def smalltalk(text, history, ai_on):
    # Returns a friendly reply for greetings, thanks, "who are you" and similar, or None if it is not small talk
    t = _norm(text)
    if not t or len(t.split()) > 12:
        return None
    n = len(history) // 2
    last_assistant = next((m["text"] for m in reversed(history) if m["role"] == "assistant"), "")

    if GREETING.match(t):
        return _pick([
            "Hello! I can analyse any Nifty 50 stock, give you the latest closing price, or explain a finance term. "
            "What would you like to look at?",
            "Hi there! Ask me about a stock, such as \"analyse TCS and Infosys\", or \"closing price of HDFC today\".",
            "Hey! Name a stock and I will run the numbers, or ask me what a term like the Sharpe ratio means.",
        ], n)
    if HOW_ARE_YOU.match(t):
        return "I am doing well, thank you for asking. What would you like to look at today?"
    if THANKS.match(t):
        return _pick(["You are welcome! Ask me about another stock whenever you like.",
                      "Happy to help. Anything else you would like me to look at?"], n)
    if BYE.match(t):
        return "Goodbye! Come back any time you want to look at the market."
    if MAKER.search(t):
        return (f"This dashboard was built by {CREATOR}, a student of B.Sc. Economics with Data Science. "
                "I am the assistant inside it.")
    if WHO.search(t):
        return ("I am the assistant inside Nifty Portfolio Lab, built by " + CREATOR + ". I run the numbers on Nifty 50 "
                "stocks, such as return, risk and drawdown, and explain them in plain English. You can also talk to me "
                "on the Assistant page.")
    if CAPS.match(t):
        return ("Here is what I can do. I can analyse any of the 24 Nifty 50 stocks in this dashboard, covering return, "
                "risk, drawdown, beta and correlation. I can compare stocks, or rank them, for example by Sharpe ratio. "
                "I can give the latest closing price and the Nifty 50 level, and explain finance terms in plain English. "
                "Try \"analyse TCS and Infosys\", \"closing price of HDFC today\" or \"what is beta?\".")
    if ARE_YOU.search(t):
        how = ("My explanations are written by an AI model, and the numbers come from the dashboard's own calculations."
               if ai_on else "I follow rules built into this dashboard, and the numbers come from its own calculations.")
        return "I am an assistant built into this dashboard, not a person. " + how
    if PRAISE.search(t):
        return "Thank you, that is kind of you. Would you like me to look at a stock?"
    if ANGER.search(t):
        return ("Sorry about that. Tell me what you were hoping for and I will try again. "
                "For example, name a stock and I will analyse it.")
    if SORRY.match(t):
        return "No problem at all."
    if YES.match(t):
        if "which stocks" in last_assistant.lower():
            return "Great. Tell me the names, for example \"TCS and Infosys\"."
        return "Sure. Which stock would you like to look at?"
    if NO.match(t):
        return "No problem. I am here whenever you need me."
    if ACK.match(t):
        return "Great. Ask me about a stock whenever you are ready."
    if JOKE.search(t):
        return _pick(JOKES, n)
    if MARKET_OPEN.search(t):
        return market_status()
    if TIME.search(t):
        return f"It is {pd.Timestamp.now(tz=IST):%I:%M %p} in India.".replace(" 0", " ", 1)
    if DATE.search(t):
        return f"Today is {pd.Timestamp.now(tz=IST):%A, %d %B %Y}."
    return None

# ---------- The Nifty 50 index ----------
def wants_index(text):
    t = _norm(text)
    if re.search(r"\b(best|stocks?|which|rank|top|worst|safest|riskiest|sharpe|risk|volatil\w+|compare)\b", t):
        return None
    if not re.search(r"\b(today|now|doing|closing|close|closed|level|performing|so far|status|update)\b", t):
        return None
    if re.search(r"\bsensex\b", t):
        return "sensex"
    if re.search(r"\b(nifty|market|markets|index|indices)\b", t):
        return "nifty"
    return None

def index_answer(kind):
    today = pd.Timestamp.today().normalize()
    end = today + pd.Timedelta(days=1)
    start = end - pd.Timedelta(days=21)
    s = load_benchmark(str(start.date()), str(end.date()))
    if s is None or len(s) < 2:
        return None
    last, prev = float(s.iloc[-1]), float(s.iloc[-2])
    change = last / prev - 1
    when = f"{s.index[-1]:%A, %d %b %Y}"
    out = []
    if kind == "sensex":
        out.append("I only track the Nifty 50 here, not the Sensex, so here is the Nifty 50.")
    out.append(f"The **Nifty 50** last closed at {last:,.2f} on {when}, "
               f"{'up' if change >= 0 else 'down'} {abs(change):.2%} from the previous close.")
    if pd.Timestamp(s.index[-1]).normalize() != today:
        out.append("Today's close is not available yet (the market may still be open, or it is a weekend or holiday), "
                   "so this is the latest close.")
    out.append("Data comes from Yahoo Finance and can be delayed. This is not investment advice.")
    return "\n\n".join(out)

# ---------- Advice requests ----------
ADVICE_WORDS = re.compile(r"\b(should i (buy|sell|invest|hold|put)|is it (a )?(good|safe|right) (time|idea|buy|investment)|"
                          r"worth (buying|investing)|good (stock|buy|investment|pick)|buy or sell|"
                          r"which (stock )?(should i|to) (buy|invest)|best (stock|stocks) to (buy|invest)|"
                          r"what should i (buy|invest)|recommend|will .* (go up|rise|fall|crash)|price target)\b")
ADVICE_PREFACE = ("I cannot tell you what to buy or sell, and nobody can promise a return. "
                  "What I can do is show how it has behaved, so here is what the data says.")
ADVICE_ONLY = ("I cannot tell you what to buy or sell, and nobody can promise a return. What I can do is show how "
               "stocks have behaved: their return, risk and drawdown. Try \"which stocks have the best Sharpe ratio?\" "
               "or name a stock and I will analyse it.")

def wants_advice(text):
    return bool(ADVICE_WORDS.search(_norm(text)))

# ---------- Finance terms ----------
CONCEPTS = [
    (r"sharpe", "The Sharpe ratio is the return a stock earned above a risk-free investment (7% here), divided by its volatility. Higher means more reward per unit of risk. Below zero means it earned less than a safe investment."),
    (r"sortino", "The Sortino ratio is like the Sharpe ratio, but it only counts downside swings as risk, so it does not punish a stock for rising quickly."),
    (r"volatil|standard deviation", "Volatility is how much a price swings, measured as the standard deviation of daily returns scaled to a year. Higher volatility means a bumpier ride."),
    (r"drawdown", "Maximum drawdown is the worst fall from a previous peak to a later low. It shows the real pain an investor would have felt."),
    (r"\bcvar\b|expected shortfall", "CVaR (expected shortfall) is the average loss on the worst 5% of days. It looks further into the tail than VaR."),
    (r"\bvar\b|value at risk", "Value at Risk (VaR) at 95% is the one-day loss that is exceeded on only 5% of days."),
    (r"\bbeta\b", "Beta measures how much a stock moves compared with the Nifty 50. Above 1 means it amplifies market moves, below 1 means it moves less."),
    (r"\balpha\b", "Alpha is the return a stock earned beyond what its beta to the market would explain. Positive alpha means it beat what its risk level suggested."),
    (r"correlat", "Correlation shows how closely two stocks move together, from minus 1 to 1. Stocks that do not move together reduce portfolio risk without reducing expected return."),
    (r"diversif", "Diversification means holding stocks that do not move together, which lowers portfolio risk without lowering expected return."),
    (r"\bcagr\b|compound annual", "CAGR is the steady yearly growth rate that would turn the starting price into the ending price."),
    (r"frontier", "The efficient frontier is the set of portfolios that give the highest expected return for each level of risk."),
    (r"markowitz|mean variance|modern portfolio", "Modern Portfolio Theory, from Harry Markowitz, says you should judge a stock by how it changes the whole portfolio's risk and return, not on its own. The optimizer in this dashboard is built on it."),
    (r"optimi[sz]", "The optimizer searches for the weights that give the best Sharpe ratio (or the lowest risk) for a set of stocks, with a cap on how much any one stock can hold."),
    (r"backtest|walk forward", "A walk-forward backtest lets the optimizer see only past data, then holds its weights on data it has not seen, repeating through history. It shows how a strategy would really have done."),
    (r"in sample|out of sample|out of sample", "In-sample results are measured on the same data the model was fitted on, so they flatter it. Out-of-sample results use data the model has not seen, which is a fairer test."),
    (r"survivorship", "Survivorship bias means only looking at companies that are still around today, which makes past results look better than they were."),
    (r"rebalanc", "Rebalancing means resetting a portfolio back to its target weights, for example every quarter, because prices drift the weights over time."),
    (r"transaction cost|basis point|\bbps\b", "Transaction costs are what it costs to trade. A basis point is one hundredth of one percent, so 10 basis points is 0.1% of the amount traded."),
    (r"risk free", "The risk-free rate is what you could earn with almost no risk, such as a government bond. This dashboard assumes 7% a year."),
    (r"nifty", "The Nifty 50 is an index of 50 of the largest companies listed on the National Stock Exchange of India. It is a common benchmark for the Indian market."),
    (r"sensex", "The Sensex is an index of 30 large companies listed on the Bombay Stock Exchange. This dashboard tracks the Nifty 50 instead."),
    (r"portfolio", "A portfolio is the collection of investments you hold. What matters is how the holdings behave together, not just each one alone."),
    (r"pe ratio|p e ratio|price to earnings", "The price-to-earnings ratio is a share price divided by the company's earnings per share. A higher number means investors are paying more for each rupee of profit."),
    (r"dividend", "A dividend is a share of profit a company pays out to its shareholders, usually per share."),
    (r"market cap", "Market capitalisation is a company's share price multiplied by the number of shares, which is the market's value for the whole company."),
    (r"bull market", "A bull market is a long period when prices are rising and investor confidence is high."),
    (r"bear market", "A bear market is a period when prices fall by roughly 20% or more from a recent peak."),
    (r"\betf\b|index fund", "An ETF or index fund holds a basket of stocks that tracks an index, so one purchase spreads your money across many companies."),
]

def concept_hits(text):
    t = _norm(text)
    return [d for pattern, d in CONCEPTS if re.search(pattern, t)][:2]

FALLBACK = [
    "I am not sure how to answer that one. I am built for Nifty 50 stocks and the finance behind them. Try "
    "\"analyse Reliance and ITC\", \"closing price of ITC today\" or \"what is the Sharpe ratio?\".",
    "That is a bit outside what I do. I can analyse any of the 24 Nifty 50 stocks, give closing prices, and explain "
    "finance terms. What would you like to look at?",
]

def fallback(text, n=0):
    return _pick(FALLBACK, n)