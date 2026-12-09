def recommend_books(category):

    recommendations = {
        "programming": ["Python", "Java", "C Programming"],
        "mathematics": ["Mathematics", "Statistics", "Discrete Mathematics"],
        "computer": ["Computer Networks", "Operating Systems", "DBMS"]
    }

    category = category.lower()

    return recommendations.get(
        category,
        ["Python", "Mathematics", "Computer Networks"]
    )