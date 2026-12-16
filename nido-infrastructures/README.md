### Reservation schema

MySQL 8 initializes `db/init.sql` only when `mysql_data` is first created. Updating that file does not change an existing volume.

The application-facing `reservations` contract is `id_reservation INT UNSIGNED AUTO_INCREMENT PRIMARY KEY`, `id_room SMALLINT UNSIGNED NOT NULL`, `date DATE NOT NULL`, `start_time TIME NOT NULL`, `end_time TIME NOT NULL`, and `status VARCHAR(16) NOT NULL DEFAULT 'confirmed'`. The room foreign key retains `ON DELETE CASCADE`. Times support half-hour values, but MySQL `TIME` also permits other values; neither time ordering, overlap, half-hour alignment, nor a status vocabulary is enforced by this schema. `24:00:00` is a valid end time. The existing hourly `time_slots` table remains available and is not required for new reservations.

#### Start with a fresh database

If an existing development volume has an older schema, recreate it from `nido-infrastructures`:

```powershell
docker compose down -v
docker compose up -d
```

**Warning:** `docker compose down -v` permanently deletes the database volume and all data in it. Only run it when you no longer need that data. Starting a new database for the first time requires only `docker compose up -d`.
## Migración 003: propietario de las reservas

En bases de datos ya existentes, realizar una copia de seguridad antes de migrar.
La migración `db/migrations/003_reservation_owner.sql` añade `reservations.user_id`
como nullable y una clave foránea a `users`. Las reservas históricas quedan sin
propietario (`NULL`) y no se borran ni se reasignan.

Ejecutar una sola vez desde `nido-infrastructures`:

```powershell
docker compose exec -T mysql mysql -uroot -pnido_123 nido_db < db/migrations/003_reservation_owner.sql
```

En instalaciones nuevas, `db/init.sql` ya crea `user_id` y `revoked_tokens`.
No ejecutar la migración 003 si `reservations.user_id` ya existe.
El volumen MySQL existente no vuelve a ejecutar `init.sql` automáticamente.
