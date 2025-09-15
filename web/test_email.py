import smtplib

try:
    server = smtplib.SMTP_SSL('mx.benado.app', 465, timeout=10)
    server.login('jc.muhinyuzi@it-365.ca', '6B~p4h8P82')
    print("SMTP connection successful")
    server.quit()
except Exception as e:
    print("SMTP connection failed:", e)
