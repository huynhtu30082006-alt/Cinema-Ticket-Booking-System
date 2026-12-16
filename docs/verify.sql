-- Expect 0 rows: double-booked seats
SELECT showseat_id, COUNT(*) FROM bookings_booking
WHERE status = 'CONFIRMED' GROUP BY showseat_id HAVING COUNT(*) > 1;

-- Expect 0 rows: ShowSeat status out of sync with Booking
SELECT ss.id, ss.status, b.id AS booking_id
FROM showtimes_showseat ss
LEFT JOIN bookings_booking b ON b.showseat_id = ss.id AND b.status = 'CONFIRMED'
WHERE (ss.status = 'BOOKED') <> (b.id IS NOT NULL);
