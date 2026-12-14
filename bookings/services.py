from django.db import DatabaseError, IntegrityError, transaction

from showtimes.models import ShowSeat

from .models import Booking


class BookingError(Exception):
    status_code = 500
    code = "booking_error"
    message = "Could not complete the booking."

    def __init__(self, message=None):
        super().__init__(message or self.message)
        self.message = message or self.message


class SeatNotFound(BookingError):
    status_code = 404
    code = "seat_not_found"
    message = "Show seat not found."


class SeatAlreadyBooked(BookingError):
    status_code = 409
    code = "seat_already_booked"
    message = "Seat already booked."


class BookingDatabaseError(BookingError):
    status_code = 503
    code = "database_error"
    message = "Database error, please try again."


def book_seat(user, showseat_id):
    try:
        with transaction.atomic():
            try:
                # Khóa dòng ghế: request khác phải chờ ở đây
                showseat = ShowSeat.objects.select_for_update().get(pk=showseat_id)
            except ShowSeat.DoesNotExist:
                raise SeatNotFound() from None

            # Kiểm tra SAU KHI đã khóa
            if showseat.status != ShowSeat.Status.AVAILABLE:
                raise SeatAlreadyBooked()

            booking = Booking.objects.create(
                user=user,
                showseat=showseat,
                status=Booking.Status.CONFIRMED,
            )
            showseat.status = ShowSeat.Status.BOOKED
            showseat.save(update_fields=["status"])
            return booking
    except BookingError:
        raise
    except IntegrityError:
        raise SeatAlreadyBooked() from None
    except DatabaseError:
        raise BookingDatabaseError() from None