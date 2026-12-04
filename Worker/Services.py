import httpx
from fastapi import UploadFile
from pydantic_ai import BinaryContent
from pydantic_ai.exceptions import (
    AgentRunError,
    ModelConnectionError,
    ModelContextWindowExceededError,
    ModelHTTPError,
    ModelQuotaExceededError,
    ModelRateLimitError,
    ModelServerError,
    ModelTimeoutError,
    ModelUnavailableError,
    UnexpectedModelBehavior,
)

from Exceptions.InvoiceExecptions import InvalidFileError
from Exceptions.ModelExceptions import (
    ModelBadGatewayException,
    ModelContextTooLargeException,
    ModelRateLimitException,
    ModelTimeoutException,
    ModelUnavailableException,
)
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
        except (ModelTimeoutError, httpx.TimeoutException) as exc:
            raise ModelTimeoutException(
                "O serviço de IA demorou mais do que o esperado para responder. Tente novamente."
            ) from exc

        except (ModelConnectionError, httpx.RequestError) as exc:
            raise ModelBadGatewayException(
                "Não foi possível conectar ao serviço de IA."
            ) from exc

        except (ModelRateLimitError, ModelQuotaExceededError) as exc:
            raise ModelRateLimitException(
                "Limite de requisições do serviço de IA atingido. Tente novamente em instantes."
            ) from exc

        except ModelUnavailableError as exc:
            raise ModelUnavailableException(
                "O serviço de IA está temporariamente indisponível. Tente novamente em instantes."
            ) from exc

        except ModelServerError as exc:
            raise ModelBadGatewayException(
                "O serviço de IA retornou um erro interno."
            ) from exc

        except ModelContextWindowExceededError as exc:
            raise ModelContextTooLargeException(
                "O conteúdo do arquivo excede o limite suportado pelo modelo."
            ) from exc

        except ModelHTTPError as exc:
            if exc.status_code == 400:
                raise InvalidFileError(
                    "O arquivo está corrompido ou não pôde ser processado."
                ) from exc
            if exc.status_code == 429:
                raise ModelRateLimitException(
                    "Limite de requisições do serviço de IA atingido. Tente novamente em instantes."
                ) from exc
            if exc.status_code in (502, 503, 504):
                raise ModelUnavailableException(
                    "O serviço de IA está temporariamente indisponível. Tente novamente em instantes."
                ) from exc
            raise ModelBadGatewayException(
                "Falha na comunicação com o serviço de IA."
            ) from exc

        except (UnexpectedModelBehavior, AgentRunError) as exc:
            raise ModelBadGatewayException(
                "Não foi possível interpretar a resposta do serviço de IA."
            ) from exc

        validar_conteudo_fatura(result.output)

        return WorkerOut.model_validate(result.output.model_dump())
