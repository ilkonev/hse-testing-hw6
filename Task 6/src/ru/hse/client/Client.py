from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse
from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient


class Client:
    def __init__(
        self,
        auth_source: str | IAuthorizationSource,
        data_source: IAccountDataSource | None,
    ) -> None:
        if isinstance(auth_source, str) and data_source is None:
            base_api_client = ApiClient(auth_source)
            self.account_manager = AccountManager(base_api_client, base_api_client)
        elif not isinstance(auth_source, str) and data_source is not None:
            self.account_manager = AccountManager(auth_source, data_source)
        else:
            raise ValueError("An authorization source and data source are required")

    def register(self, login: str, password: str) -> Account | None:
        size = len(self.account_manager.get_exceptions())
        account = self.account_manager.register(login, password)
        if account is None:
            exs = self.account_manager.get_exceptions()[size:]
            for oe in exs:
                if oe.response.code in [
                    OperationResponse.NULL_ARGUMENT,
                    OperationResponse.ALREADY_INITIATED,
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.CONNECTION_ERROR,
                ]:
                    raise oe
                else:
                    print(oe)
        return account

    def login(self, login: str, password: str) -> Account | None:
        size = len(self.account_manager.get_exceptions())
        account = self.account_manager.login(login, password)
        if account is None:
            exs = self.account_manager.get_exceptions()[size:]
            for oe in exs:
                if oe.response.code in [
                    OperationResponse.NULL_ARGUMENT,
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.CONNECTION_ERROR,
                    OperationResponse.ALREADY_LOGGED,
                    OperationResponse.NO_USER_INCORRECT_PASSWORD,
                ]:
                    raise oe
                else:
                    print(oe)
        return account

    def logout(self, account: Account | None) -> bool:
        size = len(self.account_manager.get_exceptions())
        result = self.account_manager.logout(account)
        if not result:
            exs = self.account_manager.get_exceptions()[size:]
            for oe in exs:
                if oe.response.code in [
                    OperationResponse.UNDEFINED_ERROR,
                    OperationResponse.NULL_ARGUMENT,
                    OperationResponse.NOT_LOGGED,
                    OperationResponse.INCORRECT_SESSION,
                    OperationResponse.CONNECTION_ERROR,
                ]:
                    raise oe
                else:
                    print(oe)
        return result

    @staticmethod
    def get_balance(account: Account) -> float:
        response = account.get_balance()
        if response.code == OperationResponse.SUCCEED:
            return response.body
        if response.code == OperationResponse.INCORRECT_RESPONSE:
            print(response)
        else:
            raise OperationException(response)
        return float("nan")

    @staticmethod
    def withdraw(account: Account, amount: float) -> float:
        response = account.withdraw(amount)
        if response.code == OperationResponse.SUCCEED:
            return response.body
        if response.code == OperationResponse.INCORRECT_RESPONSE:
            print(response)
        else:
            raise OperationException(response)
        return float("nan")

    @staticmethod
    def deposit(account: Account, amount: float) -> float:
        response = account.deposit(amount)
        if response.code == OperationResponse.SUCCEED:
            return response.body
        if response.code == OperationResponse.INCORRECT_RESPONSE:
            print(response)
        else:
            raise OperationException(response)
        return float("nan")
