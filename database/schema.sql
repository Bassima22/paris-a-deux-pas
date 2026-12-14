CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS source (
    id_source INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom VARCHAR(150) NOT NULL,
    url TEXT NOT NULL UNIQUE,
    licence TEXT,
    date_creation TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS lieu (
    id_lieu INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nom VARCHAR(255) NOT NULL,
    adresse TEXT,
    arrondissement INTEGER NOT NULL,
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,

    CHECK (latitude BETWEEN -90 AND 90),
    CHECK (longitude BETWEEN -180 AND 180),
    CHECK (arrondissement BETWEEN 1 AND 20)
);

CREATE TABLE IF NOT EXISTS document_historique (
    id_document INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_lieu INTEGER NOT NULL REFERENCES lieu(id_lieu),
    id_source INTEGER NOT NULL REFERENCES source(id_source),
    identifiant_externe TEXT NOT NULL,
    titre TEXT NOT NULL,
    contenu TEXT NOT NULL,
    siecle VARCHAR(30),
    periode TEXT,
    categorie TEXT,
    date_modification TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (id_source, identifiant_externe)
);

CREATE TABLE IF NOT EXISTS fragment (
    id_fragment INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_document INTEGER NOT NULL
        REFERENCES document_historique(id_document)
        ON DELETE CASCADE,
    contenu TEXT NOT NULL,
    position INTEGER NOT NULL,
    embedding VECTOR,

    UNIQUE (id_document, position)
);

CREATE TABLE IF NOT EXISTS synchronisation (
    id_sync INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_source INTEGER NOT NULL REFERENCES source(id_source),

    date_debut TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    date_fin TIMESTAMPTZ,

    statut VARCHAR(30) NOT NULL DEFAULT 'en_cours',

    nb_recuperes INTEGER DEFAULT 0,
    nb_inseres INTEGER DEFAULT 0,
    nb_modifies INTEGER DEFAULT 0,
    nb_inchanges INTEGER DEFAULT 0,
    nb_rejetes INTEGER DEFAULT 0,

    message_erreur TEXT,

    CHECK (statut IN (
        'en_cours',
        'succes',
        'avertissement',
        'echec'
    ))
);