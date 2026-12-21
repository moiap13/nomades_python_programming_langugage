from datetime import datetime

from .user import User


class Post:
    def __init__(
        self,
        id: str = "",
        title: str = "",
        content: str = "",
        content_summary: str = "",
        author: User | None = None,
        created_at: datetime = datetime.now(),
    ):
        self.id = id
        self.title = title
        self.content = content
        self.author = author
        self.created_at = created_at
        self.content_summary = content_summary

    @staticmethod
    def from_dict(source: dict[str, str]) -> "Post":
        author_data = source.get("author", None)
        author = User.from_dict(author_data) if author_data else None

        return Post(
            id=source.get("id", ""),
            title=source.get("title", ""),
            content=source.get("content", ""),
            author=author,
            created_at=source.get("created_at", ""),
            content_summary=source.get("content_summary", ""),
        )

    def to_dict(
        self, include_id: bool = False, include_author: bool = True
    ) -> dict[str, str]:
        post_dict = {
            "title": self.title,
            "content": self.content,
            "created_at": self.created_at,
            "content_summary": self.content_summary,
        }

        if include_id:
            post_dict["id"] = self.id

        if include_author and self.author:
            post_dict["author"] = self.author.to_dict(include_id=True)

        return post_dict

    def is_author(self, author: User | str) -> bool:
        """
        Check if the given author is the author of the post

        Args:
            author (User | str): The author to check, can be a User object or a
                string representing the author's id

        Returns:
            bool: True if the given author is the author of the post, False otherwise
        """
        if type(author) not in (User, str):
            return False

        if type(author) == str:
            return self.author.id == author

        return self.author == author
