import { Entity, PrimaryGeneratedColumn, Column } from 'typeorm'

@Entity()
export class TfRecordLog {
    @PrimaryGeneratedColumn()
    id: number

    @Column({ type: 'integer' })
    record_id: number

    @Column({ type: 'integer', nullable: true })
    from_segment_id: number

    @Column({ type: 'integer' })
    to_segment_id: number

    @Column({ type: 'text', nullable: true })
    note: string

    @Column({ type: 'datetime', default: () => 'CURRENT_TIMESTAMP' })
    created_at: Date
}
