import os, sys
sys.path.append(os.dirname(os.dirname(__file__)))

from google.cloud.firestore import Client, DocumentSnapshot, DocumentReference

from models.user import User
from models.post import Post

import user_firestore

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
    author_ref: DocumentReference = db.collection('users').document(post.author.id)

    _, doc_ref = db.collection('posts').add(post.to_dict(include_author=False) | {'author': author_ref})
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
    # TODO: implement the function to get all posts from the firestore database
    return []

def get_by_firestore_id(firestore_id: str, db: Client) -> Post | None:
    """
    Get a post by it's firestore document id

    Args:
        firestore_id (str): The firestore document id of the post to get
        db (Client): The firestore client object

    Returns:
        Post | None: The post data as a Post object, or None if the post is not found
    """
    # TODO: implement the function to get a post by its firestore document id from the firestore database
    return None

def get_by_author(author: User, db: Client) -> list[Post]:
    """
    Get all posts by a given author
    /!\ the author is a user object, but in the database the authors are stored as reference

    Args:
        author (User): The author of the posts to get
        db (Client): The firestore client object

    Returns:
        list[Post]: A list of Post objects, or an empty list if no posts are found
    """
    # TODO: To implement the `get_user_by_author` function in the
    return []
