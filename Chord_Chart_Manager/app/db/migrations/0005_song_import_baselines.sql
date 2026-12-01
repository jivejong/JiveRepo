-- What the Word document said for each song at its last import. The loader
-- compares the document, this baseline and the library to decide which fields
-- an import may update. Kept apart from songs so the song API never returns it.
CREATE TABLE public.song_import_baselines (
    song_id     INTEGER PRIMARY KEY REFERENCES public.songs(id) ON DELETE CASCADE,
    fields      JSONB NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT clock_timestamp()
);
