# d5hivekit/send_email.py
import smtplib
import ssl
import time
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

#import clts_pcp as clts

from . import state

from .get_secret import get_secret

RESEND_HOSTS = {"pc1395"}

def send_email(subject, toem, email_addresses, gmail_creds=None, resend_creds=None,
               reply_to="ppimenta@ipmaia.pt"):
    """Email the clts report. Return (list_sent, list_of_errors)."""
    sent, ems, errors = [], 0, []
    html, toem = "", ""
    lenmsg = 0

    
    use_resend = state.enviro == "render" or state.hostname.lower() in RESEND_HOSTS
    secret_file = resend_creds if use_resend else gmail_creds

    if secret_file is None:
        creds = None
        error = f"no credentials file given for {state.enviro} ({state.hostname})"
    else:
        creds, error = get_secret(secret_file)

    if error:
        errors.append(error)
    else:
        try:
            #toem = clts.listtimes()
            
            text =  f"{toem}"
            html = f'<html><body style="font-family:Manrope;">{toem}<hr color=orange>'

            text +=  f"This message (approx. {len(toem)+len(html) + 120} chars) is an automated notification."
            html +=  f"This message (approx. {len(toem)+len(html) + 120} chars) is an automated notification.</body></html>"
            

            if use_resend:
                import resend
                resend.api_key = creds["api-key"]
                for i, address in enumerate(email_addresses):
                    if i:
                        time.sleep(3)
                    try:
                        resend.Emails.send({"from": creds["from"], "to": address,
                                            "subject": subject, "html": html})
                        sent.append(address)
                        lenmsg = len(html.encode("utf-8"))

                    except Exception as e:
                        errors.append(f"{address}: {e}")
            else:
                message = MIMEMultipart("alternative")
                message["Subject"] = subject
                message["From"] = creds["UserFrom"]
                message["To"] = ", ".join(email_addresses)
                message["Reply-To"] = reply_to
                message.attach(MIMEText(text, "plain", "utf-8"))
                message.attach(MIMEText(html, "html", "utf-8"))

                with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=30,
                                      context=ssl.create_default_context()) as server:
                    server.login(creds["UserName"], creds["UserPwd"])
                    raw = message.as_string()
                    refused = server.sendmail(creds["UserFrom"], email_addresses, raw)
                    lenmsg = len(raw)        # headers, both parts and encoding included    

                sent = [a for a in email_addresses if a not in refused]
                errors = [f"{a}: refused" for a in refused]
        except Exception as e:
            errors.append(f"{type(e).__name__}: {e}")

    for a in sent:
        print(f"[d5hivekit.send_email()] ✅📨 email sent: {a}")
    for e in errors:
        print(f"[d5hivekit.send_email()] 🚧📨 email not sent: {e}")

    return sent, lenmsg if sent else 0, errors