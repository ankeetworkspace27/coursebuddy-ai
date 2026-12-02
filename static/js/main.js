
/**
 * CourseBuddy - Main Website Functionality
 *
 * Responsibilities:
 * 1. Search courses by keywords.
 * 2. Filter courses by category.
 * 3. Display a message when no courses match.
 */

document.addEventListener("DOMContentLoaded", function () {

    const searchInput = document.getElementById("courseSearch");
    const courseCards = document.querySelectorAll(".course-card");
    const filterButtons = document.querySelectorAll(".filter");
    const noResults = document.getElementById("noResults");

    let selectedCategory = "all";

    // Apply search and category filters together.
    function filterCourses() {

        const searchQuery = searchInput.value
            .toLowerCase()
            .trim();

        let visibleCount = 0;

        courseCards.forEach(function (card) {

            const courseName = card.dataset.course.toLowerCase();
            const courseCategory = card.dataset.category;

            const matchesSearch = courseName.includes(searchQuery);

            const matchesCategory =
                selectedCategory === "all" ||
                courseCategory === selectedCategory;

            const shouldShow = matchesSearch && matchesCategory;

            card.hidden = !shouldShow;

            if (shouldShow) {
                visibleCount++;
            }

        });

        // Show empty-state message if nothing matches.
        noResults.hidden = visibleCount !== 0;

    }

    // Search courses as the user types.
    searchInput.addEventListener("input", filterCourses);

    // Handle category button selection.
    filterButtons.forEach(function (button) {

        button.setAttribute(
            "aria-pressed",
            String(button.classList.contains("active"))
        );

        button.addEventListener("click", function () {

            filterButtons.forEach(function (item) {
                item.classList.remove("active");
                item.setAttribute("aria-pressed", "false");
            });

            button.classList.add("active");
            button.setAttribute("aria-pressed", "true");

            selectedCategory = button.dataset.filter;

            filterCourses();

        });

    });

});
