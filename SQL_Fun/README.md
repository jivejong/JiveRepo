# SQL_fun

SQL is meant for querying business data. Here it draws fireworks and sinks submarines.

## Description

A collection of "just SQL" experiments: no application code and no ORM, only scripts that render ASCII art or play small games in the query console. Paste them into a client and run them.

Files are suffixed `_pg` for PostgreSQL and `_ms` for SQL Server (T-SQL), since the two dialects diverge quite a bit for recursive CTEs, string aggregation, and stored procedures.

## Design

- **Art:** each script builds a grid of coordinates, decides which character belongs in each cell, and uses `string_agg` to turn every row of the grid into one result row. The Mandelbrot script also iterates each point with a recursive CTE.
- **Games:** tables hold the state, a view draws the board and a stored procedure handles each move. Minesweeper's flood fill is a loop around one set-based `UPDATE`.

## Quick start

PostgreSQL:

```bash
psql -d scratch -f mandelbrot_pg.sql
```

SQL Server, using Windows authentication:

```bash
sqlcmd -S localhost -d scratch -E -i minesweeper_ms.sql
```

Both assume an empty database named `scratch`. Change the connection options to match your server.

## Requirements

- PostgreSQL 11 or later for the `_pg` files.
- SQL Server 2017 or later for the `_ms` files.
- A client such as `psql`, pgAdmin, `sqlcmd`, SQL Server Management Studio or VS Code.
- UTF-8 output for the sine wave and fireworks, which use non-ASCII characters.

## Usage

**Warning:** the game scripts drop these tables if they exist, so run them in a scratch database or schema.

| Script | Tables dropped |
| --- | --- |
| `minesweeper_pg.sql` | `ms_board` |
| `minesweeper_ms.sql` | `MS_Board` |
| `battleship_pg.sql` | `shots_fired`, `ship_placements`, `games` |
| `battleship_ms.sql` | `Shots_Fired`, `Ship_Placements`, `Games` |

The PostgreSQL scripts use `CASCADE`, which also drops objects that depend on those tables.

### ASCII art

Single statements with no state. Run the whole file and read the result set as a picture.

| File | Engine | What it draws |
| --- | --- | --- |
| [circle_pg.sql](circle_pg.sql) | PostgreSQL | A filled circle from `x^2 + y^2 = r^2` over a recursive CTE grid. |
| [mandelbrot_pg.sql](mandelbrot_pg.sql) | PostgreSQL | The Mandelbrot set, iterating `Z = Z^2 + C` per point, with characters banded by escape speed. |
| [sine_wave_pg.sql](sine_wave_pg.sql) | PostgreSQL | A slanted sine wave in block characters (`█ ▒ ░`). |
| [fireworks_pg.sql](fireworks_pg.sql) | PostgreSQL | Three firework bursts, each a disc cut into radiating spikes with `ATAN2` and `SIN`/`COS`, plus background sparkle. |

### Games

Run the script once to create the game, then make one call per move. Each game is implemented twice, once per SQL dialect.

| Game | PostgreSQL | SQL Server |
| --- | --- | --- |
| Minesweeper (9x9, 10 mines, flood-fill reveal) | [minesweeper_pg.sql](minesweeper_pg.sql) | [minesweeper_ms.sql](minesweeper_ms.sql) |
| Battleship (10x10, one Carrier and one Submarine) | [battleship_pg.sql](battleship_pg.sql) | [battleship_ms.sql](battleship_ms.sql) |

In every move, `x` is the column and `y` is the row. In `sqlcmd`, type `GO` after each `EXEC` to run it.

#### Minesweeper

```sql
-- PostgreSQL
CALL start_minesweeper();
CALL click_cell(5, 5);
CALL toggle_flag(1, 1);

-- SQL Server
EXEC Start_Minesweeper;
EXEC ClickCell @x = 5, @y = 5;
EXEC ToggleFlag @x = 1, @y = 1;
```

Flag a suspected mine to protect it from clicks, and call it again to remove the flag. Start a new board with `start_minesweeper` at any time.

#### Battleship

```sql
-- PostgreSQL: game 1, column 3, row 3
CALL fire_shot(1, 3, 3);

-- SQL Server
EXEC FireShot @game_id = 1, @x = 3, @y = 3;
```

The board labels rows with letters: row A is `y = 1` and row J is `y = 10`. To reset the game, run the script again. The ships are in the same places every time, so reading the script counts as spying.

## Layout

```text
SQL_Fun/
├── circle_pg.sql
├── mandelbrot_pg.sql
├── sine_wave_pg.sql
├── fireworks_pg.sql
├── minesweeper_pg.sql
├── minesweeper_ms.sql
├── battleship_pg.sql
├── battleship_ms.sql
├── license
└── README.md
```

## Skills and technologies demonstrated

- PostgreSQL and T-SQL side by side.
- Recursive CTEs, series generation and string aggregation.
- Stored procedures in PL/pgSQL and T-SQL, with views for rendering.
- Set-based game logic, including flood fill.

## Notes

- PostgreSQL games print the board with `RAISE NOTICE`, which appears in your client's message console, not the result grid. `psql` shows it by default.
- SQL Server games print messages with `PRINT`. `ClickCell`, `ToggleFlag` and `FireShot` return the board as a result set. The Minesweeper calls return no board when they refuse a move or ignore a click.
- Your first Minesweeper click can be a mine.
- Both games refuse moves off the board and after the game ends.

## Attribution

Released under the [MIT License](license), Copyright (c) 2026 Jong Lee.
