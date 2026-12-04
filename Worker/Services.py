from fastapi import UploadFile
from pydantic_ai import BinaryContent
from pydantic_ai.exceptions import ModelHTTPError

from Exceptions.InvoiceExecptions import InvalidFileError
from .AgentWorker import agent
from .Schemas import WorkerOut
from .Validators import (
    TAMANHO_MAXIMO,
    validar_conteudo_fatura,
    validar_formato,
    validar_integridade,
    validar_tamanho,
)


class AgentServices:

    @classmethod
    async def extrair_dados(cls, file: UploadFile) -> WorkerOut:
        validar_formato(file.content_type)

        conteudo = await file.read(TAMANHO_MAXIMO + 1)

        validar_tamanho(conteudo)
        validar_integridade(conteudo, file.content_type)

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

        validar_conteudo_fatura(result.output)

        return WorkerOut.model_validate(result.output.model_dump())
