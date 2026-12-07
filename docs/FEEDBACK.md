# Feedback

Owner: User. Problems found while following `docs/SCENARIOS.md`. The Tech Lead turns each entry into a task in `docs/TASKS.md` or closes it with a reason.

Entry format:

```
## FB-NN: <short title>
- Page: <URL>
- Steps:
  1. <step>
- Expected result: <text>
- Actual result: <text>
- Screenshot: <path, if available>
- Resolution: open | task <ID> | closed: <reason>
```

## FB-01: People with the same display name look identical
- Page: `/people/`
- Steps:
  1. Give two accounts the same display name.
  2. Log in as a third user and open the People page.
- Expected result: I can tell which row is which person, for example by the username.
- Actual result: Two rows show the same name and the same "Add friend" button; only opening each profile tells them apart.
- Screenshot: none
- Resolution: closed: fixed, People rows show @username next to the name.

## FB-02: Delete post removes the post at once
- Page: `/`, `/users/<username>/`, `/posts/<id>/`
- Steps:
  1. Publish a post.
  2. Press "Delete post", which sits next to "Edit post" and "Like".
- Expected result: The site asks me to confirm, because the post cannot be restored.
- Actual result: The post is gone after one press, together with its comments and likes.
- Screenshot: none
- Resolution: closed: fixed, "Delete post" opens a confirmation with a "Yes, delete" button.

## FB-03: Long comments and bios are typed into a one-line box
- Page: `/posts/<id>/`, `/profile/edit/`
- Steps:
  1. Type a comment of several sentences (up to 500 characters are allowed), or a long bio (up to 300).
- Expected result: I can read the whole text before I send it.
- Actual result: The box is one line high, so only part of the text is visible.
- Screenshot: none
- Resolution: closed: fixed, the comment and bio boxes are multi-line.

## FB-04: Writing boxes are labelled only "Text:"
- Page: `/`, `/users/<username>/`, `/posts/<id>/`
- Steps:
  1. Open the feed, your profile or a post.
- Expected result: The label says what the box is for, such as a new post or a comment.
- Actual result: Both the post box and the comment box are labelled "Text:".
- Screenshot: none
- Resolution: closed: fixed, the boxes are labelled "Post text" and "Comment".
