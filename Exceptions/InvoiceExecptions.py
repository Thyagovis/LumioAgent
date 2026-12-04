class InvoiceError(Exception):
    """Erro base do processamento de faturas."""

class UnsupportedFileTypeError(InvoiceError):
    pass

class FileTooLargeError(InvoiceError):
    pass

class InvalidFileError(InvoiceError):
    pass

class InvalidContentError(InvoiceError):
    pass