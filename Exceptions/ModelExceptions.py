class ModelError(Exception):
    """Erro base de comunicação ou execução do modelo de IA."""


class ModelTimeoutException(ModelError):
    """Tempo limite excedido ao aguardar resposta do modelo."""


class ModelRateLimitException(ModelError):
    """Limite de requisições ou cota do provedor de IA atingido."""


class ModelUnavailableException(ModelError):
    """Provedor de IA temporariamente indisponível ou sobrecarregado."""


class ModelBadGatewayException(ModelError):
    """Falha de comunicação, erro 5xx ou resposta inesperada do provedor de IA."""


class ModelContextTooLargeException(ModelError):
    """Conteúdo enviado excede a janela de contexto suportada pelo modelo."""
