import { Entity, PrimaryGeneratedColumn, Column, Unique } from 'typeorm'

@Entity()
@Unique(['date', 'account_name'])
export class AccountBalance {
    @PrimaryGeneratedColumn()
    id: number

    @Column({ type: 'text' })
    date: string

    @Column({ type: 'text' })
    account_name: string

    @Column({ type: 'real', default: 0 })
    amount: number

    @Column({ type: 'datetime', default: () => 'CURRENT_TIMESTAMP' })
    created_at: Date
}
