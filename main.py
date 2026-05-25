from fastapi import FastAPI, HTTPException, BackgroundTasks, status
from pydantic import BaseModel
import time
import httpx
import logging
import random

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("CoreBank")

app = FastAPI(title="Core Bancario Simulado - Tpaga")

class TransferRequest(BaseModel):
    transaction_id: int
    account_id: int
    amount_cents: int

RAILS_WEBHOOK_URL = "http://localhost:3000/api/v1/webhooks/transfers/transfer_result"
MAX_AMOUNT_CENTS = 100000000 # $1.000.000 COP en centavos

def notify_rails_webhook(transaction_id: int, status_result: str):
    """
    Tarea en segundo plano que simula el procesamiento bancario 
    y reporta el resultado de vuelta a Rails de forma asíncrona.
    """
    logger.info(f"--- [BANCO] Procesando transacción {transaction_id} internamente... ---")
    sleep = random.randint(3, 5)
    time.sleep(sleep)

    payload = {
        "transfer_id": transaction_id,
        "status": status_result
    }

    try:
        with httpx.Client() as client:
            logger.info(f"--- [BANCO] Enviando Webhook a Rails para Tx {transaction_id} con resultado: {status_result} ---")
            response = client.post(RAILS_WEBHOOK_URL, json=payload, timeout=5.0)
            
            if response.status_code == 200:
                logger.info(f"--- [BANCO] Webhook entregado con éxito a Rails para Tx {transaction_id} ---")
            else:
                logger.error(f"--- [BANCO ERROR] Rails rechazó el webhook con código: {response.status_code} ---")
                
    except httpx.RequestError as exc:
        logger.error(f"--- [BANCO CRITICAL] No se pudo conectar con Rails: {exc} ---")


@app.post("/process_transfer", status_code=status.HTTP_200_OK)
async def process_transfer(request: TransferRequest, background_tasks: BackgroundTasks):
    # REGLA DE NEGOCIO: Si el monto supera $1.000.000 COP, rechaza la transferencia
    if request.amount_cents > MAX_AMOUNT_CENTS:
        logger.warning(f"--- [BANCO RECHAZO] Tx {request.transaction_id} supera el límite de un millón. ---")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Monto supera el límite máximo permitido de $1.000.000 COP."
        )

    final_status = "success"

    background_tasks.add_task(notify_rails_webhook, request.transaction_id, final_status)

    return {
        "status": "accepted",
        "message": "Transacción recibida y en proceso de validación bancaria."
    }
