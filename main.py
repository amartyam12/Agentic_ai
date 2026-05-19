import os
import re
import json

from dotenv import load_dotenv
from imap_tools import MailBox, AND
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage

load_dotenv()

IMAP_HOST = os.getenv("IMAP_HOST")
IMAP_USER = os.getenv("IMAP_USER")
IMAP_PASSWORD = os.getenv("IMAP_PASSWORD")
IMAP_FOLDER = "INBOX"

#CHAT_MODEL = "tinyllama:latest"
CHAT_MODEL = "llama-3.1-8b-instant"

def connect():
    mailbox = MailBox(IMAP_HOST).login(
        IMAP_USER,
        IMAP_PASSWORD,
    )

    mailbox.folder.set(IMAP_FOLDER)

    return mailbox


def list_unread_emails(limit: int = 5) -> str:
    """Return unread email metadata."""

    print(f"Listing last {limit} unread emails...")

    with connect() as mb:
        unread = list(
            mb.fetch(
                criteria=AND(seen=False),
                headers_only=True,
                reverse=True,
                limit=limit,
                mark_seen=False,
            )
        )

    if not unread:
        return "No unread emails found."

    return json.dumps(
        [
            {
                "uid": mail.uid,
                "date": mail.date.astimezone().strftime(
                    "%Y-%m-%d %H:%M"
                ),
                "subject": mail.subject,
                "sender": mail.from_,
            }
            for mail in unread
        ],
        indent=2,
    )


def read_email(uid: str) -> str:
    """Read full email by UID."""

    print(f"Reading email UID {uid}...")

    with connect() as mb:
        mail = next(
            mb.fetch(
                AND(uid=uid),
                mark_seen=False,
            ),
            None,
        )

    if not mail:
        return f"No email found with UID {uid}."

    body = mail.text or mail.html or "No content."

    return (
        f"UID: {mail.uid}\n"
        f"Subject: {mail.subject}\n"
        f"From: {mail.from_}\n"
        f"Date: {mail.date}\n\n"
        f"{body}"
    )


def summarize_email(uid: str) -> str:
    """Summarize email by UID."""

    print(f"Summarizing email UID {uid}...")

    with connect() as mb:
        mail = next(
            mb.fetch(
                AND(uid=uid),
                mark_seen=False,
            ),
            None,
        )

    if not mail:
        return f"No email found with UID {uid}."

    body = mail.text or mail.html or ""

    prompt = f"""
    Summarize the following email briefly.

    Subject: {mail.subject}
    Sender: {mail.from_}
    Date: {mail.date}

    Email Content:
    {body}
    """

    response = raw_llm.invoke(
        [HumanMessage(content=prompt)]
    )

    return response.content


raw_llm = ChatGroq(groq_api_key=os.getenv("GROQ_API_KEY"), model=CHAT_MODEL)


def chat_with_model(user_message: str) -> str:
    response = raw_llm.invoke(
        [HumanMessage(content=user_message)]
    )

    return response.content


if __name__ == "__main__":

    print(
        "\nWelcome to the Email Assistant!\n"
        "\nExamples:"
        "\n- list last 5 emails"
        "\n- show 10 unread mails"
        "\n- read email 123"
        "\n- summarize mail 123"
        "\n- quit\n"
    )

    while True:

        user_input = input("You: ").strip()

        if not user_input:
            continue

        text = user_input.lower()

        # =========================
        # QUIT
        # =========================
        if "quit" in text or "exit" in text:
            print("Goodbye!")
            break

        # =========================
        # LIST EMAILS
        # =========================
        if any(
            word in text
            for word in ["list", "show", "display"]
        ):

            if "email" in text or "mail" in text:

                # Extract number from sentence
                match = re.search(r"\b(\d+)\b", text)

                count = (
                    int(match.group(1))
                    if match
                    else 5
                )

                print(list_unread_emails(count))
                print()

                continue

        # =========================
        # READ EMAIL
        # =========================
        if any(
            word in text
            for word in ["read", "open"]
        ):

            if "email" in text or "mail" in text:

                match = re.search(
                    r"\b(\d+)\b",
                    text,
                )

                if not match:
                    print(
                        "Please provide email UID.\n"
                    )
                    continue

                uid = match.group(1)

                print(read_email(uid))
                print()

                continue

        # =========================
        # SUMMARIZE EMAIL
        # =========================
        if (
            "summarize" in text
            or "summary" in text
        ):

            if "email" in text or "mail" in text:

                match = re.search(
                    r"\b(\d+)\b",
                    text,
                )

                if not match:
                    print(
                        "Please provide email UID.\n"
                    )
                    continue

                uid = match.group(1)

                print(summarize_email(uid))
                print()

                continue

        # =========================
        # DEFAULT CHAT
        # =========================
        print(
            "Assistant:",
            chat_with_model(user_input),
        )
        print()