import struct
import zlib

from fastapi import UploadFile
from pydantic_ai import BinaryContent
from pydantic_ai.exceptions import ModelHTTPError

from .AgentWorker import agent
from .Schemas import WorkerOut
from Exceptions.InvoiceExecptions import (
    FileTooLargeError,
    InvalidContentError,
    InvalidFileError,
    UnsupportedFileTypeError,
)


class AgentServices:

    TAMANHO_MAXIMO = 15 * 1024 * 1024  # 15 MB
    FORMATOS_PERMITIDOS = {
        "application/pdf",
        "image/png",
        "image/jpeg",
        "image/webp",
    }

    @staticmethod
    def _validar_pdf(conteudo: bytes) -> bool:
        cabecalho = conteudo[:1024]
        rodape = conteudo[-1024:]
        return b"%PDF-" in cabecalho and b"startxref" in rodape and b"%%EOF" in rodape

    @staticmethod
    def _validar_png(conteudo: bytes) -> bool:
        if len(conteudo) < 33 or not conteudo.startswith(b"\x89PNG\r\n\x1a\n"):
            return False

        offset = 8
        primeiro_chunk = True
        while offset + 12 <= len(conteudo):
            length = struct.unpack(">I", conteudo[offset:offset + 4])[0]
            chunk_type = conteudo[offset + 4:offset + 8]
            fim_dados = offset + 8 + length
            fim_chunk = fim_dados + 4

            if fim_chunk > len(conteudo):
                return False

            if primeiro_chunk and chunk_type != b"IHDR":
                return False
            primeiro_chunk = False

            crc_esperado = struct.unpack(">I", conteudo[fim_dados:fim_chunk])[0]
            crc_calculado = zlib.crc32(conteudo[offset + 4:fim_dados]) & 0xFFFFFFFF
            if crc_calculado != crc_esperado:
                return False

            if chunk_type == b"IEND":
                return True

            offset = fim_chunk

        return False

    @staticmethod
    def _validar_jpeg(conteudo: bytes) -> bool:
        if len(conteudo) < 4 or not conteudo.startswith(b"\xff\xd8\xff"):
            return False
        return conteudo.rstrip(b"\x00\r\n\t ").endswith(b"\xff\xd9")

    @staticmethod
    def _validar_webp(conteudo: bytes) -> bool:
        if len(conteudo) < 16:
            return False
        if conteudo[:4] != b"RIFF" or conteudo[8:12] != b"WEBP":
            return False
        if conteudo[12:16] not in (b"VP8 ", b"VP8L", b"VP8X"):
            return False
        riff_size = struct.unpack("<I", conteudo[4:8])[0]
        return riff_size >= 8 and riff_size + 8 <= len(conteudo)

    @classmethod
    def _validar_integridade(cls, conteudo: bytes, content_type: str) -> None:
        validadores = {
            "application/pdf": cls._validar_pdf,
            "image/png": cls._validar_png,
            "image/jpeg": cls._validar_jpeg,
            "image/webp": cls._validar_webp,
        }
        validador = validadores.get(content_type)
        if validador and not validador(conteudo):
            raise InvalidFileError(
                "O arquivo está corrompido ou não corresponde ao formato informado."
            )

    @classmethod
    async def extrair_dados(cls, file: UploadFile):

        if file.content_type not in cls.FORMATOS_PERMITIDOS:
            raise UnsupportedFileTypeError("Formato não suportado.")

        conteudo = await file.read(cls.TAMANHO_MAXIMO + 1)

        if not conteudo:
            raise InvalidFileError("O arquivo está vazio.")

        if len(conteudo) > cls.TAMANHO_MAXIMO:
            raise FileTooLargeError("O arquivo excede o limite permitido.")

        cls._validar_integridade(conteudo, file.content_type)

        try:
            result = await agent.run([
                BinaryContent(
                    data=conteudo,
                    media_type=file.content_type,
                )
            ])
        except ModelHTTPError as exc:
            if exc.status_code == 400:
                raise InvalidFileError(
                    "O arquivo está corrompido ou não pôde ser processado."
                ) from exc
            raise

        if not result.output.is_invoice:
            raise InvalidContentError(
                "O conteúdo do arquivo enviado não representa uma fatura de energia elétrica."
            )

        return WorkerOut.model_validate(result.output.model_dump())
