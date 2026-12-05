from pathlib import Path
import time

import pandas as pd
from sqlalchemy import MetaData, Table, func, select, update

from app.config.connect import engine

from app.mailer import build_message, open_smtp

EXCEL_PATH = Path(__file__).parent / "users.xlsx"

def read_mail_db(emails: list[str]) -> set[str]:
    users = Table("users", MetaData(), autoload_with=engine)

    stmt = (
        select(func.lower(func.trim(users.c.email)))
        .where(func.lower(func.trim(users.c.email)).in_(emails))
    )

    with engine.connect() as conn:
        return set(conn.scalars(stmt))


def read_excel():
    df = pd.read_excel(EXCEL_PATH)

    # -> email
    df["email"] = df["email"].astype(str).str.strip().str.lower()

    existentes = read_mail_db(df["email"].unique().tolist())
    df["en_db"] = df["email"].isin(existentes)

    for _, row in df.iterrows():
        estado = "ya existe" if row["en_db"] else "no se encuentra"
        print(f"{row['email']}: {estado}")

    print(f"\nEn la DB: {df['en_db'].sum()} / {len(df)}")
    #print("Cantidad de mails:",df["email"].count())
    return df

def notify_users(df: pd.DataFrame, dry_run: bool = True):
    # -> Solo los que estan en la DB, un mail por persona
    destinatarios = df.loc[df["en_db"], ["email", "password"]].drop_duplicates("email")

    if dry_run:
        for row in destinatarios.itertuples():
            print(f"Se enviaria mail a {row.email}")
        print(f"\nTotal: {len(destinatarios)} (no se envio nada)")
        return []

    enviados, fallidos = 0, []

    with open_smtp() as smtp:
        for row in destinatarios.itertuples():
            try:
                smtp.send_message(build_message(row.email, row.password))
                enviados += 1
                print("Se envio ok", row.email)
            except Exception as e:
                fallidos.append(row.email)
                print(f"ERR {row.email}: {e}")
            time.sleep(1)

    print(f"\nEnviados: {enviados} | Fallidos: {len(fallidos)}")
    return fallidos
