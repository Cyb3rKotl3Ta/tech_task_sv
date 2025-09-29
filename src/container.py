from .repositories import UserRepository, AddressRepository, CreditCardRepository
from .services import UserService, AddressService, CreditCardService
from .api_clients import FakerAPIClient
from .config import config


class DIContainer:
    def __init__(self):
        self._user_repository = UserRepository()
        self._address_repository = AddressRepository()
        self._credit_card_repository = CreditCardRepository()

        self._user_service = UserService(self._user_repository)
        self._address_service = AddressService(
            self._address_repository, self._user_repository
        )
        self._credit_card_service = CreditCardService(
            self._credit_card_repository, self._user_repository
        )

        self._api_client = FakerAPIClient(
            base_url=config.api.fakerapi_base_url, timeout=config.api.request_timeout
        )

    @property
    def user_service(self) -> UserService:
        return self._user_service

    @property
    def address_service(self) -> AddressService:
        return self._address_service

    @property
    def credit_card_service(self) -> CreditCardService:
        return self._credit_card_service

    @property
    def api_client(self) -> FakerAPIClient:
        return self._api_client


container = DIContainer()
