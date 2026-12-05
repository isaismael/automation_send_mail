from app.config.connect import authenticate
from app.app import app

class Automation:
    def start(self):
        try:
            authenticate()
            print("Conexion OK!")

            app.start()
        except Exception as error:
            print("Error: ", error)

if __name__ == "__main__":
    Automation().start()