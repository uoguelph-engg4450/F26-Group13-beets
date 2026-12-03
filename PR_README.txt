ENGG*4450 Group 13 - December 2nd, 2026

Pull Request #4: Feature/like songs

This pull request adds the feature of liking a song as a field in the database. Migrations are built in for existing users so that they can update their program to include liked songs, without any hassle.

Note: point the `BEETSDIR` environment variable to the directory where the library should be installed. Otherwise, the library will be installed by default to the user's home directory at `~/Music`.

To like and unlike tracks, run:

```bash
uv run beet like title:"Title"
uv run beet unlike album:"Album"
```

For example, to clear all likes from songs, run:

```bash
uv run beet unlike liked:true
```

To run the unit and migration tests, run:

```bash
uv run pytest test/ui/commands/test_like.py
uv run pytest test/library/test_migrations.py
```