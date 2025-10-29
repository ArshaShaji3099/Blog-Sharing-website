from django.core.mail.backends.smtp import EmailBackend as SMTPEmailBackend
import ssl

class RelaxedSSLEmailBackend(SMTPEmailBackend):
    """
    A custom email backend that uses a relaxed SSL context to bypass 
    certificate verification errors common in proxy environments.
    (Use only for development/testing)
    """
    def open(self):
        self.ssl_context = ssl.create_default_context()
        self.ssl_context.check_hostname = False
        self.ssl_context.verify_mode = ssl.CERT_NONE

        if self.connection:
            self.connection_class = self.connection.__class__
            self.connection = None 

        if not self.connection:
            return super().open()

        return True
