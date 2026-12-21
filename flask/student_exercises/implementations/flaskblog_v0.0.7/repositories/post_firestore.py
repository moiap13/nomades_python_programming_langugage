import os, sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from google.cloud.firestore import Client, DocumentSnapshot, DocumentReference

from models.user import User
from models.post import Post

from exceptions.post import PostNotFoundError

# import user_firestore


def __to_post(source: DocumentSnapshot) -> Post:
    if type(source) != DocumentSnapshot:
        raise ValueError(
            f"{type(source)} != DocumentSnaptshot, can't convert to Post type"
        )

    post_data: dict = source.to_dict()
    post_data["id"] = source.id
    post_data["author"] = post_data["author"].get().to_dict() | {
        "id": post_data["author"].id
    }

    return Post.from_dict(post_data)


def add_post(post: Post, db: Client) -> Post:
    """
    Add a post to the firestore database
    The author is stored as a firestore DocumentReference

    Args:
        post (Post): The post to add
        db (Client): The firestore client object

    Returns:
        Post: The post that was added, with the id field set to the firestore document id
    """
    # implement the function to add a post to the firestore database
    author_ref: DocumentReference = db.collection("users").document(post.author.id)

    _, doc_ref = db.collection("posts").add(
        post.to_dict(include_author=False) | {"author": author_ref}
    )
    post.id = doc_ref.id
    return post


def get_all(db: Client) -> list[Post]:
    """
    Get all posts from the firestore database

    Args:
        db (Client): The firestore client object

    Returns:
        list[Post]: A list of Post objects, or an empty list if no posts are found
    """
    # implement the function to get all posts from the firestore database
    posts: list[Post] = []
    for post_snap in db.collection("posts").get():
        posts.append(__to_post(post_snap))

    return posts


def get_by_firestore_id(firestore_id: str, db: Client) -> Post:
    """
    Get a post by it's firestore document id

    Args:
        firestore_id (str): The firestore document id of the post to get
        db (Client): The firestore client object

    Returns:
        Post | None: The post data as a Post object, or None if the post is not found
    """
    # implement the function to get a post by its firestore document id from the firestore database
    post_snap: DocumentSnapshot = db.collection("posts").document(firestore_id).get()
    if not post_snap.exists:
        raise PostNotFoundError(
            f"Post with firestore_id='{firestore_id}' not found in database"
        )
    return __to_post(post_snap)


def get_by_author(author: User, db: Client) -> list[Post]:
    """
    Get all posts by a given author
    /!\\ the author is a user object, but in the database the authors are stored as reference

    Args:
        author (User): The author of the posts to get
        db (Client): The firestore client object

    Returns:
        list[Post]: A list of Post objects, or an empty list if no posts are found
    """
    # To implement the `get_user_by_author` function in the
    if not author.id:
        return []

    author_ref: DocumentReference = db.collection("users").document(author.id)
    author_posts: list[DocumentSnapshot] = (
        db.collection("posts").where("author", "==", author_ref).get()
    )
    return [__to_post(post_snap) for post_snap in author_posts]


def delete_post(firestore_id: str, db: Client) -> None:
    db.collection("posts").document(firestore_id).delete()


if __name__ == "__main__":
    from pathlib import Path
    import firebase_admin
    from firebase_admin import credentials, firestore

    CURR_DIR: Path = Path(__file__).parent.parent
    FIRESTORE_CREDS: str = CURR_DIR / "config" / "firestore-creds.json"

    _cred = credentials.Certificate(FIRESTORE_CREDS)
    firebase_admin.initialize_app(_cred)
    db = firestore.client()

    u1 = User(id="3l8xyHCqOX2DlAf8Kuj6")

    # post = Post(
    #     title="Test Post",
    #     content="This is a test post",
    #     author=u1,
    # )

    # added_post = add_post(post, db)
    # print(f"Added post: {added_post.to_dict(include_id=True)}")

    # all_posts = get_all(db)
    # print(f"All posts: {[post.to_dict(include_id=True) for post in all_posts]}")

    # author: User = User(id="3l8xyHCqOX2DlAf8Kuj6")
    # author_post = get_by_author(author, db)
    # print(
    #     f"All posts for author='{author.id}': {[post.to_dict(include_id=True) for post in author_post]}"
    # )

    post = get_by_firestore_id("WKSzQXMJqsTrYcji7UNG", db)
    print(post.to_dict(include_id=True))
