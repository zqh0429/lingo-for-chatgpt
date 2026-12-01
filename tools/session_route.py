"""Resolve a session's physical evidence writer from verified sheet titles."""


def evidence_writer(language, titles):
    if not language or language != language.strip().lower():
        raise ValueError("Resolve the language code before saving")
    if language == "en":
        if {"Knowledge", "Practice_Log"} <= titles:
            return "Practice_Log"
        raise ValueError("English core is incomplete")
    japanese = {"JP_Items", "JP_Practice_Log"}
    if language == "ja" and titles & japanese:
        if japanese <= titles:
            return "JP_Practice_Log"
        raise ValueError("Japanese storage is incomplete")
    if {"Items_Input", "Events_Input"} <= titles:
        return "Events_Input"
    raise ValueError("Shared storage is unavailable")
