from typing import Optional

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.OperationResponse import OperationResponse


class Account:
    def __init__(self, login: str) -> None:
        self.storage: "Optional[IAccountDataSource]" = None
        self.login = login
        self.active_session: Optional[int] = None

    def get_login(self) -> str:
        return self.login

    def get_active_session(self) -> Optional[int]:
        return self.active_session

    def withdraw(self, amount: float) -> OperationResponse:
        storage = self.storage
        if storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE

        session = self.active_session
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = storage.withdraw(self.login, session, amount)
        connection_error = OperationResponse.CONNECTION_ERROR_RESPONSE
        incorrect_session = OperationResponse.INCORRECT_SESSION_RESPONSE
        not_logged = OperationResponse.NOT_LOGGED_RESPONSE
        return self._normalize_response(
            response,
            {
                OperationResponse.CONNECTION_ERROR: connection_error,
                OperationResponse.INCORRECT_SESSION: incorrect_session,
                OperationResponse.NOT_LOGGED: not_logged,
                OperationResponse.UNDEFINED_ERROR: response,
            },
            {OperationResponse.NO_MONEY, OperationResponse.SUCCEED},
        )

    def deposit(self, amount: float) -> OperationResponse:
        storage = self.storage
        if storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE

        session = self.active_session
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = storage.deposit(self.login, session, amount)
        connection_error = OperationResponse.CONNECTION_ERROR_RESPONSE
        not_logged = OperationResponse.NOT_LOGGED_RESPONSE
        return self._normalize_response(
            response,
            {
                OperationResponse.CONNECTION_ERROR: connection_error,
                OperationResponse.NOT_LOGGED: not_logged,
                OperationResponse.UNDEFINED_ERROR: response,
            },
            {OperationResponse.SUCCEED},
        )

    def get_balance(self) -> OperationResponse:
        storage = self.storage
        if storage is None:
            return OperationResponse.CONNECTION_ERROR_RESPONSE

        session = self.active_session
        if session is None:
            return OperationResponse.NOT_LOGGED_RESPONSE

        response = storage.get_balance(self.login, session)
        connection_error = OperationResponse.CONNECTION_ERROR_RESPONSE
        not_logged = OperationResponse.NOT_LOGGED_RESPONSE
        return self._normalize_response(
            response,
            {
                OperationResponse.CONNECTION_ERROR: connection_error,
                OperationResponse.NOT_LOGGED: not_logged,
                OperationResponse.INCORRECT_SESSION: OperationResponse(
                    OperationResponse.INCORRECT_SESSION
                ),
                OperationResponse.UNDEFINED_ERROR: response,
            },
            {OperationResponse.SUCCEED},
        )

    @staticmethod
    def _normalize_response(
        response: OperationResponse,
        mapped_responses: dict[int, OperationResponse],
        codes_with_numeric_body: set[int],
    ) -> OperationResponse:
        mapped_response = mapped_responses.get(response.code)
        if mapped_response is not None:
            return mapped_response
        if response.code in codes_with_numeric_body and isinstance(
            response.body, float
        ):
            return OperationResponse(response.code, response.body)
        return OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)

    def init_data_storage(self, accounts_data: IAccountDataSource) -> None:
        self.storage = accounts_data
