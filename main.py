import os
from googleapiclient.discovery import build
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model

load_dotenv()

GOOGLE_SPREADSHEET_API_KEY = os.getenv("GOOGLE_SPREADSHEET_API_KEY")
GOOGLE_SPREADSHEET_ID = os.getenv("GOOGLE_SPREADSHEET_ID")
GOOGLE_SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME")
GOOGLE_GEMINI_API_KEY = os.getenv("GOOGLE_GEMINI_API_KEY")


def get_spreadsheet_data():
    """Fetch spreadsheet data"""
    service = build("sheets", "v4", developerKey=GOOGLE_SPREADSHEET_API_KEY)
    all_rows = (
        service.spreadsheets()
        .values()
        .get(spreadsheetId=GOOGLE_SPREADSHEET_ID, range=GOOGLE_SHEET_NAME)
        .execute()["values"]
    )
    with open("last_row.txt") as file:
        last_row = int(file.read())
    new_rows = all_rows[last_row:]
    headers = all_rows[0]
    return all_rows, new_rows, headers


def summarize_with_ai(text):
    system_prompt = """
    You are a helpful assistant that summarize spreadsheet data.
    You will receive new rows that were added to a Google spreadsheet.
    Please provide a clear, concise summary of this data
    """

    model = init_chat_model(
        "gemini-3.5-flash-lite",
        api_key=GOOGLE_GEMINI_API_KEY,
        model_provider="google_genai",
    )
    message = [
        {"role": "system", "content": system_prompt},
        {
            "role": "user",
            "content": f"Here are the new rows from the spreadsheet \n {text}",
        },
    ]
    response = model.invoke(message).content
    return response


all_rows, new_rows, headers = get_spreadsheet_data()
total_rows = len(all_rows)
with open("last_row.txt", "w") as file:
    file.write(str(total_rows))

message = f"Headers:{headers} \nNew rows: {new_rows}"
print(message)

summary = summarize_with_ai(new_rows)


print("ALL ROWS", all_rows)
print("NEW ROWS", new_rows)
print(summary)
