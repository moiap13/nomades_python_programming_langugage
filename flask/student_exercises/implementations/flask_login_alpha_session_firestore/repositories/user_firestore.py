# import the firestore client object to be used as type hint
from google.cloud.firestore import Client


def get_user_by_uid(uid: str, db: Client) -> dict[str, str]:
    """
    Get a user by their uid from the firestore database
    We assume uid is unique (only one uid per user)

    Args:
        uid (str): The uid of the user to get
        db (Client): The firestore client object

    Returns:
        dict[str, str]: The user data as a dictionary, or an empty dictionary if the user is not found
                        The dictionary will contians all the users fields,
                        additionally, the dictionary will contain the user's document id as "id" key
    """
    # TODO: implement the function to get a user by their uid from the firestore database
    return {}


def get_user_by_email(email: str, db: Client) -> dict[str, str]:
    """
    Get a user by their email from the firestore database
    We assume email is unique (only one email per user)

    Args:
        email (str): The email of the user to get
        db (Client): The firestore client object

    Returns:
        dict[str, str]: The user data as a dictionary, or an empty dictionary if the user is not found
                        The dictionary will contians all the users fields,
                        additionally, the dictionary will contain the user's document id as "id" key
    """
    # TODO: implement the function to get a user by their email from the firestore database
    return {}


def get_user_by_firestore_id(firestore_id: str, db: Client) -> dict[str, str]:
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
    # TODO: implement the function to get a user by their firestore document id from the firestore database
    return {}


def add_user(user: dict[str, str], db: Client) -> dict[str, str]:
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
    # TODO: implement the function to add a new user to the firestore database
    return {}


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

    added_user = add_user(user, db)
    retrived_user = get_user_by_uid("testuser", db)

    assert retrived_user["uid"] == "testuser"
    assert (
        retrived_user["pwd"]
        == "382d700319077f8a057f95a94d67be197842e3a7a1cd522488e1763cb7122051"
    )
    assert retrived_user["salt"] == "testsalt"
    assert retrived_user["firstname"] == "Test"
    assert retrived_user["lastname"] == "User"
    assert retrived_user["email"] == "test@test.com"
