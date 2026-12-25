from app import create_app
app = create_app()
if __name__ == "__main__" :
    app.run(debug=True)

#flask --app run db migrate -m "create tasks table"

#flask --app run db upgrade
