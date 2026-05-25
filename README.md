# Core Bancario Simulado - Tpaga

Este proyecto simula un sistema bancario centralizado para pruebas de integración con Tpaga.

## Instalación

1. **Clona el repositorio:**
   ```bash
   git clone https://github.com/daniel-arenas-ror/core_python
   cd coreBank
   ```

2. **Crea un entorno virtual (opcional pero recomendado):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Instala las dependencias:**
   ```bash
   pip install fastapi httpx uvicorn
   ```

## Versiones recomendadas

- Python >= 3.8
- FastAPI >= 0.70.0
- httpx >= 0.23.0
- uvicorn >= 0.15.0

## Ejecución

Inicia el servidor con:
```bash
uvicorn main:app --reload
```

## Endpoint: Procesar Transferencia

### POST `/process_transfer`

Procesa una solicitud de transferencia bancaria y notifica el resultado a un webhook externo.

#### Request Body (JSON)

```
{
  "transaction_id": 123,
  "account_id": 456,
  "amount_cents": 100000
}
```

- `transaction_id` (int): ID único de la transacción.
- `account_id` (int): ID de la cuenta de destino.
- `amount_cents` (int): Monto en centavos de peso colombiano (COP).

#### Respuestas

- **200 OK**
  ```
  {
    "status": "accepted",
    "message": "Transacción recibida y en proceso de validación bancaria."
  }
  ```
- **422 Unprocessable Entity**
  ```
  {
    "detail": "Monto supera el límite máximo permitido de $1.000.000 COP."
  }
  ```

#### Notas
- Si el monto supera $1.000.000 COP, la transferencia es rechazada.
- El resultado de la transferencia se notifica de forma asíncrona a un webhook configurado en `RAILS_WEBHOOK_URL`.
