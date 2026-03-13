def calculate_carbon(data):
    youtube = float(data.get("youtube", 0))
    emails = float(data.get("emails", 0))
    searches = float(data.get("searches", 0))
    ai_prompts = float(data.get("ai_prompts", 0))

    # Carbon factors (approximate values in grams CO2)
    youtube_co2 = youtube * 36
    email_co2 = emails * 4
    search_co2 = searches * 0.2
    ai_co2 = ai_prompts * 2

    total = youtube_co2 + email_co2 + search_co2 + ai_co2

    return {
        "youtube": round(youtube_co2, 2),
        "emails": round(email_co2, 2),
        "searches": round(search_co2, 2),
        "ai": round(ai_co2, 2),
        "total": round(total, 2)
    }