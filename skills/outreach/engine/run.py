"""Draft a personalized message for review without invoking a mail or browser client."""


def run(data, root):
    role, candidate = data["role"].strip(), data["name"].strip()
    reason = data["reason"].strip()
    if not role or not candidate or not reason:
        raise ValueError("Cần người nhận, vai trò và lý do liên hệ.")
    if data.get("language") == "en":
        subject = f"An opportunity in {role}"
        body = f"Hi {candidate},\n\nI'm reaching out about a {role} role. {reason}\n\nWould you be open to a brief conversation?"
    else:
        subject = f"Trao đổi về vị trí {role}"
        body = f"Chào {candidate},\n\nTôi muốn trao đổi với bạn về vị trí {role}. {reason}\n\nBạn có tiện trao đổi ngắn về cơ hội này không?"
    if data.get("template"):
        body = data["template"].replace("{name}", candidate).replace("{role}", role).replace("{reason}", reason)
    return {"status": "draft", "subject": subject, "body": body}

