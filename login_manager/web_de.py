from imaplib import IMAP4_SSL
from dotenv import dotenv_values
from email import message_from_bytes
import time

class WebDeImapClient:
    def __init__(self):
        self.config = dotenv_values("../.env")
        # connect to host using SSL
        self.imap = IMAP4_SSL(self.config["IMAP_SERVER"])
        self.login()
    
    # login to server
    def login(self):
        self.imap.login(self.config["EMAIL"], self.config["EMAILPWD"])
    
    # close the connection and logout
    def logout(self):
        self.imap.close()
        self.imap.logout()

    def get_verification_code(self) -> str:
        self.imap.select('EA')
        num_unseen = 0

        # TODO break while loop, otherwise app could be stuck here forever
        while num_unseen == 0:
            status, items = self.imap.search(None, "Unseen") # maybe change to unseen in the future
            if items[0] != b'':
                num_unseen = 1
            time.sleep(1)
        

        if status == "OK":
            self.imap.store(items[0],'+FLAGS','\Seen')
            for n, num in enumerate(items[0].split(), 1):
                resp, data = self.imap.fetch(num, '(RFC822)')

                body = data[0][1]
                msg = message_from_bytes(body)
                code = msg["Subject"].split(":")[-1].strip()
                self.logout()
                return code
        else:
            self.logout()
            return ""