from app.read_and_register import read_excel, notify_users
import pandas as pd


class App:
    def start(self):
        try:
            print("App -> start")
            df = read_excel()
            notify_users(df, dry_run=False)
        except Exception as e:
            raise e



app = App()