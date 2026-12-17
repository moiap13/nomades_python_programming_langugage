class User:
    def __init__(
        self,
        id: str = "",
        firstname: str = "",
        lastname: str = "",
        email: str = "",
        uid: str = "",
        pwd: str = "",
        salt: str = "",
        pp: str = "",
    ):
        self.id = id
        self.firstname = firstname
        self.lastname = lastname
        self.email = email
        self.uid = uid
        self.pwd = pwd
        self.salt = salt
        self.pp = pp

    @staticmethod
    def from_dict(source: dict[str, str]) -> "User":
        return User(
            id=source.get("id", ""),
            firstname=source.get("firstname", ""),
            lastname=source.get("lastname", ""),
            email=source.get("email", ""),
            uid=source.get("uid", ""),
            pwd=source.get("pwd", ""),
            salt=source.get("salt", ""),
            pp=source.get("pp", ""),
        )

    def to_dict(
        self, include_id: bool = False, include_pwd: bool = False
    ) -> dict[str, str]:
        user_dict = {
            "firstname": self.firstname,
            "lastname": self.lastname,
            "email": self.email,
            "uid": self.uid,
            "pp": self.pp,
        }

        if include_id:
            user_dict["id"] = self.id

        if include_pwd:
            user_dict["pwd"] = self.pwd
            user_dict["salt"] = self.salt

        return user_dict

    def get_full_name(self) -> str:
        return f"{self.firstname.capitalize()} {self.lastname.capitalize()}"

    def get_ui_avatars_url(self) -> str:
        return f"https://ui-avatars.com/api/?name={self.firstname}+{self.lastname}&background=random&color=random&size=200"

    def __repr__(self) -> str:
        return f"User(id={self.id}, email={self.email}, uid={self.uid})"

    def __str__(self) -> str:
        return f"User(id={self.id}, email={self.email}, uid={self.uid})"

    def __eq__(self, other: "User") -> bool:
        if type(other) != (User):
            return False

        if not self.id and not other.id:
            return False

        return self.id == other.id
