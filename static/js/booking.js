
document.addEventListener("DOMContentLoaded", () => {

    const seats = document.querySelectorAll(".cinema-seat");
    const form = document.getElementById("booking-form");
    const bookButton = document.getElementById("book-button");
    const seatLabel = document.getElementById("selected-seat");
    const priceLabel = document.getElementById("total-price");
    const message = document.getElementById("booking-message");
    const availableCount = document.getElementById("available-count");

    let selectedSeat = null;
    let isBooking = false;

    function formatPrice(price) {
        return Number(price).toLocaleString("vi-VN") + " VND";
    }

    function showMessage(text, type) {
        message.textContent = text;
        message.className = "alert alert-" + type + " mt-3";
        message.hidden = false;
    }

    function updateSummary() {
        seatLabel.textContent = selectedSeat
            ? selectedSeat.dataset.seatNumber
            : "None";

        priceLabel.textContent = selectedSeat
            ? formatPrice(selectedSeat.dataset.price)
            : "0 VND";

        if (bookButton) {
            bookButton.disabled = !selectedSeat || isBooking;
        }
    }

    function clearSelection() {
        seats.forEach(seat => {
            seat.classList.remove("selected");
            seat.setAttribute("aria-pressed", "false");
        });

        selectedSeat = null;
        updateSummary();
    }

    // Select a seat
    seats.forEach(seat => {

        seat.addEventListener("click", () => {

            if (seat.disabled || isBooking) return;

            const wasSelected = selectedSeat === seat;

            clearSelection();
            message.hidden = true;

            if (!wasSelected) {
                selectedSeat = seat;
                seat.classList.add("selected");
                seat.setAttribute("aria-pressed", "true");
            }

            updateSummary();
        });

    });

    // Refresh seat status from Backend
    async function refreshSeats() {

        const response = await fetch(form.dataset.seatsUrl, {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("Cannot refresh seats");
        }

        const data = await response.json();

        data.seats.forEach(item => {

            const seat = Array.from(seats).find(
                button => Number(button.dataset.showseatId)
                    === item.showseat_id
            );

            if (!seat) return;

            seat.classList.remove(
                "available", "vip", "booked", "selected"
            );

            seat.dataset.price = item.price;
            seat.disabled = item.status !== "AVAILABLE";

            if (seat.disabled) {
                seat.classList.add("booked");
            } else {
                seat.classList.add(
                    item.seat_type === "VIP" ? "vip" : "available"
                );
            }

        });

        const available = data.seats.filter(
            seat => seat.status === "AVAILABLE"
        ).length;

        availableCount.textContent =
            `${available}/${data.seats.length} seats available`;
    }

    // Submit booking request
    form.addEventListener("submit", async event => {

        event.preventDefault();

        if (!selectedSeat || isBooking || !bookButton) return;

        const targetSeat = selectedSeat;
        const seatId = Number(targetSeat.dataset.showseatId);

        isBooking = true;
        bookButton.disabled = true;
        bookButton.textContent = "Processing...";

        const csrfToken = form.querySelector(
            "[name=csrfmiddlewaretoken]"
        ).value;

        try {

            const response = await fetch(form.dataset.bookingUrl, {
                method: "POST",
                credentials: "same-origin",

                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": csrfToken
                },

                body: JSON.stringify({
                    showseat_id: seatId
                })
            });

            const data = await response.json().catch(() => ({}));

            if (response.status === 201 && data.success) {

                targetSeat.disabled = true;
                targetSeat.classList.add("booked");

                showMessage(
                    "Booking Success! Seat " +
                    targetSeat.dataset.seatNumber +
                    " has been booked.",
                    "success"
                );

            } else if (response.status === 409) {

                targetSeat.disabled = true;
                targetSeat.classList.add("booked");

                showMessage(
                    "Seat Already Booked. Please choose another seat.",
                    "danger"
                );

            } else if (response.status === 401) {

                showMessage("Please log in again.", "warning");

            } else {

                showMessage(
                    data.message || "Booking request failed.",
                    "danger"
                );

            }

        } catch (error) {

            showMessage(
                "Unable to confirm booking result. Please check seat status.",
                "warning"
            );

        } finally {

            clearSelection();

            try {
                await refreshSeats();
            } catch (error) {
                message.textContent +=
                    " Seat status could not be refreshed. Reload the page.";
            }

            isBooking = false;
            bookButton.textContent = "Confirm Booking";
            updateSummary();

        }

    });

    updateSummary();

});
