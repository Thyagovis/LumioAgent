from datetime import date
from pydantic import BaseModel, Field


class WorkerOut(BaseModel):
    uc: str | None = Field(
        default=None,
        description="Código identificador da unidade consumidora (Instalação / UC).",
    )
    reference_month: date | None = Field(
        default=None,
        description="Mês de referência da fatura normalizado para o primeiro dia do mês (YYYY-MM-01).",
    )
    consumed_kwh: float | None = Field(
        default=None,
        description="Quantidade total de energia consumida da rede elétrica no período, em kWh.",
    )
    injected_kwh: float | None = Field(
        default=None,
        description="Quantidade de energia elétrica injetada na rede no período, em kWh.",
    )
    used_balance_kwh: float | None = Field(
        default=None,
        description="Quantidade de créditos de energia utilizados no período, em kWh.",
    )
    current_balance_kwh: float | None = Field(
        default=None,
        description="Saldo de créditos de energia atualizado disponível após as movimentações, em kWh.",
    )
    credits_expiring_kwh: float | None = Field(
        default=None,
        description="Quantidade de créditos de energia a expirar no próximo mês/ciclo, em kWh.",
    )
    due_date: date | None = Field(
        default=None,
        description="Data de vencimento da fatura no formato YYYY-MM-DD.",
    )
    notes: str | None = Field(
        default=None,
        description="Apenas avisos factuais explicitamente escritos na fatura e não cobertos pelos demais campos (ex.: bandeira tarifária, conta abaixo do valor mínimo, reclassificação, reaviso de débito). Proibido repetir dados já extraídos ou incluir opiniões, interpretações ou julgamentos.",
    )


class AgentOut(WorkerOut):
    is_invoice: bool = Field(
        description="True somente se o documento recebido for uma fatura/conta de energia elétrica; False caso contrário.",
    )
