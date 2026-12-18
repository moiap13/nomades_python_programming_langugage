# import the firestore client object to be used as type hint
import os, sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from google.cloud.firestore import Client, DocumentSnapshot

from models.user import User
from exceptions.user import UserNotFoundError


def get_user_by_uid(uid: str, db: Client) -> User:
    """
    Get a user by their uid from the firestore database
    We assume uid is unique (only one uid per user)

    Args:
        uid (str): The uid of the user to get
        db (Client): The firestore client object

    Returns:
        User | None: The user data as a User object, or None if the user is not found
    """
    # implement the function to get a user by their uid from the firestore database
    users: list[DocumentSnapshot] = db.collection("users").where("uid", "==", uid).get()
    if users == []:
        raise UserNotFoundError(f"User with uid='{uid}' not found in database")

    assert len(users) == 1

    return User.from_dict(users[0].to_dict() | {"id": users[0].id})


def get_user_by_email(email: str, db: Client) -> User:
    """
    Get a user by their email from the firestore database
    We assume email is unique (only one email per user)

    Args:
        email (str): The email of the user to get
        dict[str, str]: The user data as a dictionary, or an empty dictionary if the user is not found
                        The dictionary will contians all the users fields,
                        additionally, the dictionary will contain the user's document id as "id" key
    """
    # implement the function to get a user by their email from the firestore database
    users: list[DocumentSnapshot] = (
        db.collection("users").where("email", "==", email).get()
    )
    if users == []:
        raise UserNotFoundError(f"User with email='{email}' not found in database")

    assert len(users) == 1

    return User.from_dict(users[0].to_dict() | {"id": users[0].id})


def get_user_by_firestore_id(firestore_id: str, db: Client) -> User:
    """
    Get a user by their firestore document id from the firestore database
    We assume firestore document id is unique (only one document id per user)

    Args:
        firestore_id (str): The firestore document id of the user to get
        db (Client): The firestore client object

    Returns:
        dict[str, str]: The user data as a dictionary, or an empty dictionary if the user is not found
                        The dictionary will contians all the users fields,
                        additionally, the dictionary will contain the user's document id as "id" key
    """
    # implement the function to get a user by their firestore document id from the firestore database
    user: DocumentSnapshot = db.collection("users").document(firestore_id).get()

    if not user.exists:
        raise UserNotFoundError(
            f"User with firestore_id='{firestore_id}' not found in database"
        )

    return User.from_dict(user.to_dict() | {"id": user.id})


def add_user(user: User, db: Client) -> User:
    """
    Add a new user to the firestore database,
    using the firestore auto-generated document id as the user's id

    Args:
        user (dict[str, str]): The user data as a dictionary
        db (Client): The firestore client object

    Returns:
        dict[str, str]: The user data as a dictionary,The dictionary will contians all the users fields,
                        additionally, the dictionary will contain the user's document id as "id" key
    """
    # implement the function to add a new user to the firestore database
    _, doc_ref = db.collection("users").add(user.to_dict(include_pwd=True))
    user.id = doc_ref.id
    return user


def update_user(
    user_update_data: dict[str, str], firestore_id: str, db: Client
) -> User:
    db.collection("users").document(firestore_id).update(user_update_data)
    return get_user_by_firestore_id(firestore_id, db)


if __name__ == "__main__":
    from pathlib import Path
    import firebase_admin
    from firebase_admin import credentials, firestore

    CURR_DIR: Path = Path(__file__).parent.parent
    FIRESTORE_CREDS: str = CURR_DIR / "config" / "firestore-creds.json"

    _cred = credentials.Certificate(FIRESTORE_CREDS)
    firebase_admin.initialize_app(_cred)
    db = firestore.client()

    # The user password is: testpassword
    user = {
        "uid": "testuser",
        "pwd": "382d700319077f8a057f95a94d67be197842e3a7a1cd522488e1763cb7122051",
        "salt": "testsalt",
        "firstname": "Test",
        "lastname": "User",
        "email": "test@test.com",
    }

    # added_user = add_user(user, db)
    retrived_user = get_user_by_firestore_id("3l8xyHCqOX2DlAf8Kuj6", db)

    assert retrived_user["uid"] == "testuser"
    assert (
        retrived_user["pwd"]
        == "382d700319077f8a057f95a94d67be197842e3a7a1cd522488e1763cb7122051"
    )
    assert retrived_user["salt"] == "testsalt"
    assert retrived_user["firstname"] == "Test"
    assert retrived_user["lastname"] == "User"
    assert retrived_user["email"] == "test@test.com"
