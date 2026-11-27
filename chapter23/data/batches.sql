PRAGMA foreign_keys = ON;
CREATE TABLE lines (
    line_id TEXT PRIMARY KEY NOT NULL,
    zone TEXT NOT NULL
);
CREATE TABLE batches (
    batch_id TEXT PRIMARY KEY NOT NULL,
    line_id TEXT NOT NULL REFERENCES lines(line_id),
    mass_kg INTEGER CHECK (mass_kg >= 0)
);
INSERT INTO lines VALUES ('L1', 'north'), ('L2', 'south'), ('L3', 'west');
INSERT INTO batches VALUES
    ('001', 'L1', 12), ('002', 'L1', 0), ('003', 'L2', NULL),
    ('004', 'L2', 8), ('005', 'L2', 10);
