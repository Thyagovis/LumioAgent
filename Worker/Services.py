from pydantic_ai import BinaryContent
from fastapi import UploadFile
from .AgentWorker import agent
from Exceptions.InvoiceExecptions import FileTooLargeError, InvalidFileError, UnsupportedFileTypeError

class AgentServices:

    TAMANHO_MAXIMO = 15 * 1024 * 1024  # 15 MB
    FORMATOS_PERMITIDOS = {
        "application/pdf",
        "image/png",
        "image/jpeg",
        "image/webp",
    }

    @classmethod
    async def extrair_dados(cls, file : UploadFile):

        if file.content_type not in cls.FORMATOS_PERMITIDOS:
            raise UnsupportedFileTypeError("Formato não suportado.")

        conteudo = await file.read(cls.TAMANHO_MAXIMO + 1)

        if not conteudo:
            raise InvalidFileError("O arquivo está vazio.")

        if len(conteudo) > cls.TAMANHO_MAXIMO:
            raise FileTooLargeError("O arquivo excede o limite permitido.")

        result = await agent.run([
            BinaryContent(
                data=conteudo,
                media_type=file.content_type,
            )
        ])

        return result.output
