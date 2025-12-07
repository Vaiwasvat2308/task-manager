from task_manager import create_app

app = create_app()

if __name__ == '__main__':
    # Debug mode + hot reload + accessible from network
    app.run(debug=True, host='0.0.0.0', port=5000)
