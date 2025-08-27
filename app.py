from app import create_app, db
from app.models import User, Deposit, Withdrawal, Plan, ProfitLedger, SupportTicket, TicketReply, Notification

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Deposit': Deposit,
        'Withdrawal': Withdrawal,
        'Plan': Plan,
        'ProfitLedger': ProfitLedger,
        'SupportTicket': SupportTicket,
        'TicketReply': TicketReply,
        'Notification': Notification
    }

if __name__ == '__main__':
    app.run(debug=True)
